import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INSTALL = ROOT / "scripts" / "harness_install.py"
sys.path.insert(0, str(ROOT / "scripts"))
import harness_install  # noqa: E402


class InstallTests(unittest.TestCase):
    def test_lock_parser_reads_pins_and_skills(self):
        lock = harness_install.parse_lock(ROOT / "integrations" / "skills" / "lock.yaml")
        self.assertEqual(lock["skillsCli"], "1.12.2")
        self.assertEqual(len(lock["sources"]), 5)
        self.assertEqual(lock["sources"]["mattpocock"]["commit"], "688f28b1fffc493a91d0d92f4a41ec1a8a853194")
        skills = [skill for entry in lock["install"] for skill in entry["skills"]]
        self.assertIn("tdd", skills)
        self.assertNotIn("implement", skills)
        commands = harness_install.skill_commands(lock)
        self.assertTrue(all("@688f28b1fffc493a91d0d92f4a41ec1a8a853194" in " ".join(cmd) or "@" in " ".join(cmd) for cmd in commands))
        self.assertTrue(any("skills@1.12.2" in cmd for cmd in commands))

    def run_install(self, home, *extra):
        return subprocess.run(
            [sys.executable, str(INSTALL), "--home", str(home), "--skip-skills", *extra],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            proc = self.run_install(home, "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse((home / ".cursor" / "hooks" / "guard.py").exists())
            self.assertIn("dry run", proc.stdout)

    def test_install_and_idempotent_rerun(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            first = self.run_install(home)
            self.assertEqual(first.returncode, 0, first.stderr + first.stdout)
            guard = home / ".cursor" / "hooks" / "guard.py"
            self.assertTrue(guard.exists())
            self.assertTrue((home / ".agents" / "skills" / "deliver" / "SKILL.md").exists())
            hooks = json.loads((home / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
            self.assertIn("beforeShellExecution", hooks["hooks"])
            second = self.run_install(home)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn("unchanged", second.stdout)

    def test_existing_file_is_backed_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            dest = home / ".cursor" / "agents"
            dest.mkdir(parents=True)
            target = dest / "implementer.md"
            target.write_text("user custom agent\n", encoding="utf-8")
            proc = self.run_install(home)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual((dest / "implementer.md.bak").read_text(encoding="utf-8"), "user custom agent\n")
            self.assertIn("Implements exactly one ticket", target.read_text(encoding="utf-8"))

    def test_existing_hooks_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            cursor = home / ".cursor"
            cursor.mkdir()
            existing = {
                "version": 1,
                "hooks": {"sessionStart": [{"command": "echo keep-me"}]},
            }
            (cursor / "hooks.json").write_text(json.dumps(existing), encoding="utf-8")
            proc = self.run_install(home)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            merged = json.loads((cursor / "hooks.json").read_text(encoding="utf-8"))
            self.assertEqual(merged["hooks"]["sessionStart"][0]["command"], "echo keep-me")
            self.assertTrue(merged["hooks"]["beforeShellExecution"])


if __name__ == "__main__":
    unittest.main()
