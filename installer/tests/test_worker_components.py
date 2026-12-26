"""Exercise the public ZIP without importing a checkout's worker modules."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from installer import parts


class WorkerComponents(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        data = parts.catalog()
        files = parts.assemble(parts.ROOT, data, parts.select(data, ["worker-transport"]))
        with ZipFile(BytesIO(parts.archive(files))) as archive:
            archive.extractall(self.root)
        self.folder = self.root / "starlotus-parts/modules/worker-transport"

    def export(self, key, *flags):
        return subprocess.run([sys.executable, "-B", "components.py", key,
                               "--output", str(self.root / (key + ".zip")), *flags],
                              cwd=self.folder, capture_output=True, timeout=60)

    def test_all_selections(self):
        for key in ("broker", "mcp", "usage", "runtime", "verifier", "transport"):
            with self.subTest(component=key):
                result = self.export(key, "--apply")
                self.assertEqual(result.returncode, 0, result.stderr)
                with ZipFile(self.root / (key + ".zip")) as content:
                    content.extractall(self.root)
                folder = self.root / ("starlotus-" + key)
                meta = json.loads((folder / "component.json").read_bytes())
                self.assertEqual(key, meta["component"])
                self.assertTrue(set(parts.NOTICES) <= set(meta["sha256"]))
                for path, digest in meta["sha256"].items():
                    self.assertEqual(hashlib.sha256((folder / path).read_bytes()).hexdigest(), digest)
                self.assertEqual(key == "runtime", (folder / "worker_port/runtime.py").exists())
                if key in ("broker", "mcp", "usage"):
                    self.assertFalse((folder / "worker_port/worker_transport.py").exists())
                script = "verify.py" if key == "transport" else "check_components.py"
                args = (["WorkerPortTests.test_restart_keeps_binding_and_events",
                         "WorkerPortTests.test_export_fingerprints"] if key == "transport" else [])
                subprocess.run([sys.executable, "-B", script, *args], cwd=folder,
                               check=True, timeout=600)

    def test_no_overwrite_and_hash_refusal(self):
        target = self.root / "broker.zip"
        self.assertEqual(self.export("broker").returncode, 0)
        self.assertFalse(target.exists())
        target.write_bytes(b"mine")
        self.assertNotEqual(self.export("broker", "--apply").returncode, 0)
        self.assertEqual(target.read_bytes(), b"mine")
        (self.folder / "worker_port/usage.py").write_bytes(b"changed")
        self.assertNotEqual(self.export("usage", "--apply").returncode, 0)
        self.assertFalse((self.root / "usage.zip").exists())

    def test_full_round_trip(self):
        data = json.loads(subprocess.check_output([sys.executable, "-B", "demo.py"],
                                                  cwd=self.folder, timeout=300))
        self.assertTrue(data["verification"]["check_passed"])
        self.assertFalse(data["verification"]["import_authorized"])
        self.assertTrue(data["source_unchanged"] and data["replay_refused"])
        self.assertEqual(data["usage"]["worker_attempts"], 1)
