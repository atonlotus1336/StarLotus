"""Offline checks for the selectable file packs."""
import hashlib
import io
import json
import subprocess
from pathlib import Path
import tempfile
import unittest
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from installer import parts


class PackTests(unittest.TestCase):
    def test_catalogue_delivery_counts(self):
        rows = parts.catalog()["parts"]
        packs = [row for row in rows if row["pack_files"]]
        code = {".py", ".js", ".mjs", ".ts", ".ps1", ".sh"}
        scripted = [row for row in packs if any(Path(name).suffix in code for name in row["pack_files"])]
        external = [row for row in rows if row["delivery"] in
                    {"External service", "External host", "Design only"}]
        assert (len(scripted), len(packs) - len(scripted), len(rows) - len(packs) - len(external),
                len(external)) == (27, 10, 12, 3)
        assert {row["id"] for row in external} == {"rag-orchestrator", "herdr", "ontology"}

    def test_essentials_runs_without_the_checkout_or_site_packages(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td).resolve()
            archive = base / "tools.zip"
            subprocess.run([sys.executable, "-B", "installer/kit.py", "bundle", "--essentials",
                            "--output", str(archive), "--apply", "--yes"], cwd=parts.ROOT, check=True)
            with zipfile.ZipFile(archive) as bundle:
                self.assertFalse(any(k.endswith((".png", ".webp", ".zip", "/core.py")) for k in bundle.namelist()))
                bundle.extractall(base)
            run = [sys.executable, "-B", "-S"]
            scope = ["--database", "../state/fern.db", "--project", "Fern"]
            host = ["--harness", "codex", "--config", "../config.toml", "--state", "../state"]
            (base / "state").mkdir(mode=0o700)
            root = base / "StarLotus"
            guard = root / "modules/guards"
            self.assertTrue((guard / "destructive-patterns.json").is_file())
            self.assertTrue((guard / "dry-run-gate.py").is_file())
            subprocess.run([*run, str(guard / "test-dry-run-gate.py")], cwd=root, check=True)
            subprocess.run([*run, "modules/marm/index.py", *scope, "--build",
                            "modules/marm/example.json", "--apply"], cwd=root, check=True)
            self.assertIn(b"D-17", subprocess.check_output(
                [*run, "modules/marm/context.py", *scope], input=b"Fern export format", cwd=root))
            for action in ("attach", "probe", "detach"):
                result = subprocess.check_output([*run, "installer/lib/native.py", action, *host,
                                                  *scope, "--apply", "--yes"], cwd=root)
                if action == "probe":
                    self.assertIn("star_search", json.loads(result)["tools"])
            self.assertFalse((base / "config.toml").exists())

    def setUp(self):
        self.data = parts.catalog()
        self.ids = {p["id"]: p for p in self.data["parts"]}

    def pack(self, ids):
        return parts.assemble(parts.ROOT, self.data, parts.select(self.data, ids))

    def test_catalog_and_profiles(self):
        self.assertEqual(52, len(self.ids))
        self.assertEqual(37, sum(bool(p["pack_files"]) for p in self.ids.values()))
        self.assertEqual(9, len(self.data["profiles"]))
        for key, part in self.ids.items():
            with self.subTest(part=key):
                self.assertTrue((parts.ROOT / part["card"]).is_file())
                for dep in part["optional"] + part["requires"]:
                    self.assertIn(dep, self.ids)
                if part["pack_files"]:
                    files = self.pack([key])
                    self.assertTrue(set(parts.NOTICES).issubset(files))
                    self.assertFalse(any("system-snapshot" in f for f in files))
                else:
                    with self.assertRaises(ValueError):
                        self.pack([key])
        for ids in self.data["profiles"].values():
            archive = parts.archive(self.pack(ids))
            self.assertEqual(archive, parts.archive(self.pack(ids)))
            with zipfile.ZipFile(io.BytesIO(archive)) as z:
                self.assertIsNone(z.testzip())
                self.assertTrue(all(i.compress_type == zipfile.ZIP_STORED for i in z.infolist()))
                index = json.loads(z.read("starlotus-parts/selection.json"))
                for f, digest in index["sha256"].items():
                    self.assertEqual(digest, hashlib.sha256(z.read("starlotus-parts/" + f)).hexdigest())

    def test_digest_with_shared_dependency_once(self):
        records = parts.select(self.data, ["memory-digest", "memoryweaver"])
        self.assertEqual(["memoryweaver", "memory-digest"], [p["id"] for p in records])

    def test_examples_stay_offline(self):
        files = self.pack(["marm", "icm"])
        self.assertIn("docs/parts/examples/icm-demo/START.md", files)
        self.assertIn("docs/parts/examples/marm.md", files)
        self.assertEqual({"modules/marm/marm.py", "modules/marm/connect.py", "modules/marm/index.py",
                          "modules/marm/context.py", "modules/marm/activity.py",
                          "modules/marm/workspace.py", "modules/marm/catalog.py", "modules/marm/migrate.py"},
                         {f for f in files if f.endswith(".py")})
        self.assertIn("modules/marm/example.json", files)

    def test_invalid_selection_does_not_fall_back(self):
        for ids in [[], ["unknown"], ["guards", "ontology"], ["orchestration-core"]]:
            with self.assertRaises(ValueError):
                self.pack(ids)

    def test_cycle(self):
        self.ids["memoryweaver"]["pack_requires"] = ["memory-digest"]
        with self.assertRaises(ValueError):
            self.pack(["memoryweaver"])

    def test_refuse_changed_source(self):
        self.data["sha256"]["LICENSE"] = "0" * 64
        with self.assertRaises(ValueError):
            self.pack(["constitution"])

    def test_reject_unsafe_paths(self):
        for name in ["../secret", "docs/../LICENSE", "/abs", "docs/.env", "system-snapshot/a", "docs/a:b"]:
            with self.assertRaises(ValueError):
                parts.read_file(parts.ROOT, name)

    def test_preview_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "one.zip"
            args = ["constitution", "--output", str(target)]
            self.assertEqual(0, parts.main(args))
            self.assertEqual(0, parts.main(args + ["--yes"]))
            self.assertFalse(target.exists())
            self.assertEqual(0, parts.main(args + ["--yes", "--apply"]))
            before = target.read_bytes()
            self.assertEqual(2, parts.main(["guards", "--output", str(target), "--yes", "--apply"]))
            self.assertEqual(before, target.read_bytes())


if __name__ == "__main__":
    unittest.main()
