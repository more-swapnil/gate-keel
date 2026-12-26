import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INSTALL = ROOT / "scripts" / "harness_install.py"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests" / "unit"))
import harness_install  # noqa: E402
from sandbox_support import disposable_profile  # noqa: E402


class InstallTests(unittest.TestCase):
    def test_lock_parser_reads_pins_and_skills(self):
        lock = harness_install.parse_lock(ROOT / "integrations" / "skills" / "lock.yaml")
        self.assertEqual(lock["skillsCli"], "1.12.2")
        self.assertEqual(len(lock["sources"]), 5)
        self.assertEqual(lock["sources"]["mattpocock"]["commit"], "688f28b1fffc493a91d0d92f4a41ec1a8a853194")
        skills = [skill for entry in lock["install"] for skill in entry["skills"]]
        restricted = [skill for entry in lock["restricted"] for skill in entry["skills"]]
        self.assertEqual(skills, ["tdd", "verification-before-completion", "ponytail"])
        self.assertNotIn("implement", skills)
        self.assertNotIn("diagnosing-bugs", skills)
        self.assertNotIn("using-git-worktrees", skills)
        self.assertNotIn("grill-with-docs", skills)
        self.assertNotIn("to-spec", skills)
        self.assertIn("diagnosing-bugs", restricted)
        self.assertIn("using-git-worktrees", restricted)
        self.assertIn("grill-with-docs", restricted)
        self.assertIn("to-spec", restricted)
        commands = harness_install.skill_commands(lock)
        default_text = " ".join(" ".join(cmd) for cmd in commands)
        self.assertTrue(any("skills@1.12.2" in cmd for cmd in commands))
        self.assertTrue(any("mattpocock/skills@688f28b1fffc493a91d0d92f4a41ec1a8a853194" in cmd for cmd in commands))
        self.assertNotIn("diagnosing-bugs", default_text)
        self.assertNotIn("using-git-worktrees", default_text)
        self.assertNotIn("grill-with-docs", default_text)
        self.assertNotIn("to-spec", default_text)
        self.assertIn("tdd", default_text)
        restricted_text = " ".join(
            " ".join(cmd) for cmd in harness_install.skill_commands(lock, accepted_restricted=["diagnosing-bugs"])
        )
        self.assertIn("diagnosing-bugs", restricted_text)
        self.assertNotIn("using-git-worktrees", restricted_text)
        self.assertEqual(harness_install.KIT_VERSION, (ROOT / "VERSION").read_text(encoding="utf-8").strip())

    def test_include_restricted_is_not_blanket_approval(self):
        lock = harness_install.parse_lock(ROOT / "integrations" / "skills" / "lock.yaml")
        with self.assertRaises(SystemExit):
            harness_install.validate_restricted_selection(lock, [], True)
        selected = harness_install.validate_restricted_selection(lock, ["diagnosing-bugs"], False)
        self.assertEqual(selected, ["diagnosing-bugs"])
        text = " ".join(
            " ".join(cmd) for cmd in harness_install.skill_commands(lock, accepted_restricted=selected)
        )
        self.assertIn("diagnosing-bugs", text)
        self.assertNotIn("using-git-worktrees", text)
        self.assertNotIn("grilling", text)

    def test_cli_rejects_blanket_include_restricted_even_with_yes(self):
        with disposable_profile() as (home, _manager, _created):
            proc = self.run_install(home, "--dry-run", "--include-restricted", "--yes")
            self.assertEqual(proc.returncode, 2, proc.stderr + proc.stdout)
            combined = (proc.stdout + proc.stderr).lower()
            self.assertIn("not blanket approval", combined)
            self.assertFalse((home / ".cursor" / "hooks" / "guard.py").exists())

    def test_cli_unknown_restricted_acceptance_is_rejected(self):
        with disposable_profile() as (home, _manager, _created):
            proc = self.run_install(home, "--dry-run", "--accept-restricted", "tdd")
            self.assertEqual(proc.returncode, 2, proc.stderr + proc.stdout)
            self.assertIn("non-restricted", (proc.stdout + proc.stderr).lower())

    def test_restricted_skill_display_includes_review_fields(self):
        lock = harness_install.parse_lock(ROOT / "integrations" / "skills" / "lock.yaml")
        register = harness_install.parse_security_register(ROOT / "docs" / "SECURITY_STATUS.md")
        text = harness_install.format_restricted_skill("diagnosing-bugs", lock, register)
        self.assertIn("diagnosing-bugs", text)
        self.assertIn("mattpocock/skills", text)
        self.assertIn("688f28b1fffc493a91d0d92f4a41ec1a8a853194", text)
        self.assertIn("W007", text)
        self.assertIn("Restricted", text)
        self.assertIn("--accept-restricted diagnosing-bugs", text)

    def run_install(self, home, *extra):
        return subprocess.run(
            [sys.executable, str(INSTALL), "--home", str(home), "--skip-skills", *extra],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_dry_run_writes_nothing(self):
        with disposable_profile() as (home, _manager, _created):
            proc = self.run_install(home, "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse((home / ".cursor" / "hooks" / "guard.py").exists())
            self.assertIn("dry run", proc.stdout)

    def test_install_and_idempotent_rerun(self):
        with disposable_profile() as (home, _manager, _created):
            first = self.run_install(home)
            self.assertEqual(first.returncode, 0, first.stderr + first.stdout)
            guard = home / ".cursor" / "hooks" / "guard.py"
            self.assertTrue(guard.exists())
            self.assertTrue((home / ".agents" / "skills" / "deliver" / "SKILL.md").exists())
            manifest = json.loads((home / ".harness-kit" / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(manifest["files"])
            hooks = json.loads((home / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
            command = hooks["hooks"]["beforeShellExecution"][0]["command"]
            self.assertIn("guard.py", command)
            self.assertNotIn("python3 ./hooks/guard.py", command)
            self.assertTrue(Path(command.split('"')[1]).exists() or "python" in command)
            second = self.run_install(home)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn("unchanged", second.stdout)

    def test_existing_unmanaged_file_stops(self):
        with disposable_profile() as (home, _manager, _created):
            dest = home / ".cursor" / "agents"
            dest.mkdir(parents=True)
            target = dest / "implementer.md"
            target.write_text("user custom agent\n", encoding="utf-8")
            proc = self.run_install(home)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), "user custom agent\n")
            self.assertIn("conflict", (proc.stdout + proc.stderr).lower())

    def test_modified_managed_file_stops(self):
        with disposable_profile() as (home, _manager, _created):
            self.assertEqual(self.run_install(home).returncode, 0)
            target = home / ".cursor" / "agents" / "implementer.md"
            target.write_text("user edit\n", encoding="utf-8")
            proc = self.run_install(home)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), "user edit\n")

    def test_user_owned_file_is_never_overwritten(self):
        with disposable_profile() as (home, _manager, _created):
            dest = home / ".cursor" / "agents"
            dest.mkdir(parents=True)
            target = dest / "implementer.md"
            target.write_text("user custom agent\n", encoding="utf-8")
            proc = self.run_install(home, "--approve-conflicts")
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), "user custom agent\n")
            self.assertIn("never overwritten", (proc.stdout + proc.stderr).lower())

    def test_approve_conflicts_preserves_backup(self):
        with disposable_profile() as (home, _manager, _created):
            self.assertEqual(self.run_install(home).returncode, 0)
            target = home / ".cursor" / "agents" / "implementer.md"
            target.write_text("user edit\n", encoding="utf-8")
            proc = self.run_install(home, "--approve-conflicts")
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            backups = list((home / ".harness-kit" / "backups").rglob("*implementer.md*"))
            self.assertTrue(any(path.read_text(encoding="utf-8") == "user edit\n" for path in backups if path.is_file()))
            self.assertIn("Implements exactly one ticket", target.read_text(encoding="utf-8"))

    def test_existing_hooks_are_preserved(self):
        with disposable_profile() as (home, _manager, _created):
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

    def test_home_with_spaces(self):
        with disposable_profile() as (home, _manager, _created):
            home = home / "home with spaces"
            home.mkdir()
            proc = self.run_install(home)
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            self.assertTrue((home / ".cursor" / "hooks" / "guard.py").exists())

    def test_rejects_path_escape(self):
        with disposable_profile() as (home, _manager, _created):
            outside = home.parent / "outside"
            home = home / "nested-home"
            home.mkdir()
            outside.mkdir()
            with self.assertRaises(SystemExit):
                harness_install.safe_dest(home, outside / "evil.txt")
            with self.assertRaises(SystemExit):
                harness_install.safe_dest(home, home / ".agents" / ".." / "outside.txt")

    def test_refuses_symlink_destination(self):
        with disposable_profile() as (home, _manager, _created):
            outside = home.parent / "outside.md"
            home = home / "nested-home"
            home.mkdir()
            outside.write_text("keep\n", encoding="utf-8")
            dest_dir = home / ".cursor" / "agents"
            dest_dir.mkdir(parents=True)
            link = dest_dir / "implementer.md"
            try:
                link.symlink_to(outside)
            except OSError:
                self.skipTest("symlink creation is not permitted")
            with self.assertRaises(SystemExit):
                harness_install.safe_dest(home, link)
            proc = self.run_install(home)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(outside.read_text(encoding="utf-8"), "keep\n")

    def test_rollback_after_injected_failure(self):
        with disposable_profile() as (home, _manager, _created):
            proc = self.run_install(home, "--fail-after", "2")
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse((home / ".cursor" / "hooks" / "guard.py").exists())
            self.assertFalse((home / ".agents" / "skills" / "deliver" / "SKILL.md").exists())

    def test_explicit_rollback_restores_previous_install(self):
        with disposable_profile() as (home, _manager, _created):
            self.assertEqual(self.run_install(home).returncode, 0)
            guard = home / ".cursor" / "hooks" / "guard.py"
            original = guard.read_text(encoding="utf-8")
            guard.write_text(original + "\n# local\n", encoding="utf-8")
            # user edit is a conflict; approve and then rollback the approved update path is separate
            proc = self.run_install(home, "--approve-conflicts")
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            rolled = subprocess.run(
                [sys.executable, str(INSTALL), "--home", str(home), "--rollback"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(rolled.returncode, 0, rolled.stderr + rolled.stdout)
            self.assertIn("# local", guard.read_text(encoding="utf-8"))

    def test_uninstall_removes_unchanged_managed_files_only(self):
        with disposable_profile() as (home, _manager, _created):
            cursor = home / ".cursor"
            cursor.mkdir()
            (cursor / "hooks.json").write_text(
                json.dumps({"version": 1, "hooks": {"sessionStart": [{"command": "echo keep-me"}]}}),
                encoding="utf-8",
            )
            unrelated = home / ".cursor" / "agents" / "custom.md"
            self.assertEqual(self.run_install(home).returncode, 0)
            unrelated.write_text("mine\n", encoding="utf-8")
            modified = home / ".agents" / "skills" / "deliver" / "SKILL.md"
            modified.write_text(modified.read_text(encoding="utf-8") + "\n# edited\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(INSTALL), "--home", str(home), "--uninstall"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            self.assertFalse((home / ".cursor" / "hooks" / "guard.py").exists())
            self.assertTrue(modified.exists())
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "mine\n")
            hooks = json.loads((cursor / "hooks.json").read_text(encoding="utf-8"))
            self.assertEqual(hooks["hooks"]["sessionStart"][0]["command"], "echo keep-me")
            self.assertNotIn("beforeShellExecution", hooks.get("hooks", {}))
            self.assertTrue((home / ".harness-kit" / "uninstall-report.txt").exists())
            self.assertTrue((home / ".cursor" / "agents").exists())
            self.assertFalse((home / ".cursor" / "hooks").exists())
            self.assertFalse((home / ".agents" / "skills" / "new-project").exists())
            manifest = json.loads((home / ".harness-kit" / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(any(path.endswith("SKILL.md") for path in manifest.get("files", {})))

    def test_missing_python_stops_install(self):
        with disposable_profile() as (home, _manager, _created):
            env = os.environ.copy()
            env["PATH"] = str(home / "empty-bin")
            (home / "empty-bin").mkdir()
            proc = subprocess.run(
                [sys.executable, str(INSTALL), "--home", str(home), "--skip-skills"],
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse((home / ".cursor" / "hooks" / "guard.py").exists())

    def test_force_cannot_bypass_install_or_cleanup(self):
        with disposable_profile() as (home, _manager, _created):
            proc = subprocess.run(
                [sys.executable, str(INSTALL), "--home", str(home), "--skip-skills", "--force"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("--force is not supported", proc.stdout)

    def test_rejects_root_and_repo_install_homes(self):
        drive = Path(ROOT.anchor)
        for target in (drive, ROOT):
            proc = subprocess.run(
                [sys.executable, str(INSTALL), "--home", str(target), "--skip-skills", "--dry-run", "--yes"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse((target / ".harness-kit" / "manifest.json").exists() and target == ROOT)


if __name__ == "__main__":
    unittest.main()
