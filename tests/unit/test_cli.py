import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "bin" / "gate-keel.js"
sys.path.insert(0, str(ROOT / "tests" / "unit"))
from sandbox_support import disposable_profile  # noqa: E402


def run_cli(*args, cwd=None):
    return subprocess.run(
        ["node", str(CLI), *args],
        cwd=cwd or ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class CliTests(unittest.TestCase):
    def test_package_json_exposes_unpublished_gate_keel_bin(self):
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertEqual(package["name"], "gate-keel")
        self.assertEqual(package["version"], version)
        self.assertEqual(package["bin"]["gate-keel"], "bin/gate-keel.js")
        self.assertTrue(CLI.is_file())
        self.assertNotEqual(package.get("license"), "Apache-2.0")

    def test_version_matches_version_file(self):
        proc = run_cli("--version")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), (ROOT / "VERSION").read_text(encoding="utf-8").strip())

    def test_help_lists_init(self):
        proc = run_cli("--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("init", proc.stdout)
        self.assertIn("gate-keel", proc.stdout)

    def test_unknown_command_fails(self):
        proc = run_cli("publish")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("unknown command", (proc.stdout + proc.stderr).lower())

    def test_init_dry_run_writes_nothing(self):
        with disposable_profile() as (home, _manager, _created):
            proc = run_cli("init", "--home", str(home), "--skip-skills", "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            self.assertIn("dry run", proc.stdout.lower())
            self.assertFalse((home / ".cursor" / "hooks" / "guard.py").exists())

    def test_init_installs_kit_into_sandbox(self):
        with disposable_profile() as (home, _manager, _created):
            proc = run_cli("init", "--home", str(home), "--skip-skills")
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            self.assertTrue((home / ".cursor" / "hooks" / "guard.py").is_file())
            self.assertTrue((home / ".agents" / "skills" / "deliver" / "SKILL.md").is_file())

    def test_force_is_rejected(self):
        with disposable_profile() as (home, _manager, _created):
            proc = run_cli("init", "--home", str(home), "--skip-skills", "--force")
            self.assertEqual(proc.returncode, 2, proc.stderr + proc.stdout)
            self.assertIn("--force is not supported", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
