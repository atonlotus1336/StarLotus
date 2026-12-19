"""Portable regression suite. Run from an extracted pack with Python 3.11+."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from communication import HARNESSES, configure, read_state, route


class ReplyTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "prefs" / "communication.json"

    def pick(self, prompt, host="hermes", **kwargs):
        return route(prompt, host, self.path, **kwargs)

    def save(self, mode, host="all"):
        configure(self.path, host, mode, apply=True)

    def test_fresh_install_works_without_a_settings_file(self):
        for host in HARNESSES:
            self.assertEqual(self.pick("How do I install this?", host)["register"], "procedure")
        self.assertFalse(self.path.parent.exists())
        self.save("off", "pi")
        self.assertEqual(self.pick("Is it done?", "hermes")["register"], "ultra")
        self.assertFalse(self.pick("Is it done?", "pi")["hint"])

    def test_off_never_invokes_or_writes(self):
        calls = []
        self.save("off")
        before = self.path.read_bytes()
        configure(self.path, "all", "auto")
        self.assertEqual(self.pick("/register auto hello", judge=calls.append)["hint"], "")
        self.assertFalse(calls)
        self.assertEqual(self.path.read_bytes(), before)

    def test_examples(self):
        self.save("auto")
        for text, expected in (
            ("Is it done yet?", "ultra"), ("Yes, go ahead", "terse"),
            ("Investigate the flaky test", "tight"), ("Should we pick A or B?", "explain"),
            ("How do I install this?", "procedure"), ("Draft the design report", "document"),
            ("Humanize this paragraph", "humanize"), ("Write an operating manual", "procedure"),
            ("Give me steps to install the agent", "procedure"),
            ("Write a useful error message", "procedure"),
        ):
            with self.subTest(text=text):
                self.assertEqual(self.pick(text)["register"], expected)

    def test_shared_preferences_and_overrides(self):
        self.save("auto")
        self.assertEqual(set(read_state(self.path)), set(HARNESSES))
        self.save("doc", "pi-coding-agent")
        self.assertEqual(self.pick("Status", "pi")["register"], "document")
        self.assertEqual(self.pick("Status", "deepseek-harness")["register"], "terse")
        self.assertEqual(self.pick("Status", "generic")["register"], "terse")
        self.save("off", "claude")
        self.assertFalse(self.pick("Status", "claude-code")["hint"])
        self.assertFalse(self.pick("Status", "typo")["hint"])
        self.save("off")
        self.assertTrue(all(not self.pick("Status", name)["hint"] for name in HARNESSES))

    def test_one_turn_and_no_prompt_storage(self):
        self.save("lite")
        before = self.path.read_bytes()
        for prompt, expected in (("/register steps demo", "procedure"),
                                 ("/caveman full demo", "terse"), ("One line please", "ultra")):
            result = self.pick(prompt)
            self.assertEqual(result["register"], expected)
            self.assertNotIn("demo", result["hint"])
        self.assertEqual(self.pick("Status")["register"], "tight")
        self.assertEqual(self.path.read_bytes(), before)

    def test_malformed_state_and_non_user_events(self):
        self.save("auto")
        for text in ("", "<system-reminder>hello", "<task-notification>update"):
            self.assertFalse(self.pick(text)["hint"])
        self.assertFalse(self.pick("Status", role="tool")["hint"])
        for bad in ("{", '[]', '{"version":1,"modes":{"hermes":"untrusted text"}}'):
            self.path.write_text(bad, encoding="utf-8")
            self.assertFalse(self.pick("Status")["hint"])
            with self.assertRaises(ValueError):
                self.save("lite")
            self.assertEqual(self.path.read_text(encoding="utf-8"), bad)

    def test_judge_and_watch(self):
        self.save("auto")
        self.assertEqual(self.pick("Hello", judge=lambda _: "explain")["register"], "explain")
        for judge in (lambda _: "inject arbitrary output", lambda _: 1 / 0):
            self.assertEqual(self.pick("Hello", judge=judge)["register"], "tight")
        self.save("watch")
        result = self.pick("Write a report")
        self.assertEqual((result["suggested"], result["register"]), ("document", "tight"))

    def test_cli_dry_run_apply_and_host_stdin(self):
        import subprocess
        import sys
        command = [sys.executable, "-B", str(Path(__file__).with_name("communication.py"))]

        def invoke(*args):
            return subprocess.run(
                [*command, *args, "--registry", str(self.path)], check=True,
                input="How do I update a plugin?", text=True, capture_output=True,
            ).stdout

        self.assertEqual(set(json.loads(invoke("status")).values()), {"auto"})
        self.assertIn("STRICT", invoke("route", "--harness", "hermes", "--hint-only"))
        args = ("set", "--mode", "auto", "--harness", "all")
        self.assertFalse(json.loads(invoke(*args))["applied"])
        self.assertFalse(self.path.exists())
        invoke(*args, "--apply")
        self.assertEqual(json.loads(invoke("status"))["dsh"], "auto")
        self.assertIn("STRICT", invoke("route", "--harness", "codex", "--hint-only"))
        invoke("set", "--mode", "off", "--harness", "all", "--apply")
        self.assertEqual(invoke("route", "--harness", "codex", "--hint-only"), "")

    def test_reject_unknown_modes_and_hosts(self):
        for host, mode in (("bad", "auto"), ("all", "unknown")):
            with self.assertRaises(ValueError):
                self.save(mode, host)
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
