import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from fs_safety import SafetyError, reject_cleanup_target, real_home_paths  # noqa: E402
from sandbox_manager import MARKER_NAME, SandboxError, SandboxManager, load_registry  # noqa: E402


def _make_junction(link: Path, target: Path) -> None:
    proc = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise OSError(proc.stdout + proc.stderr)


class SandboxManagerTests(unittest.TestCase):
    def setUp(self):
        self.manager = SandboxManager.from_environment()
        self.created: list[str] = []

    def tearDown(self):
        for sandbox_id in self.created:
            try:
                self.manager.cleanup(sandbox_id)
            except SandboxError:
                pass

    def create(self):
        created = self.manager.create_profile()
        self.created.append(created["sandbox_id"])
        return created

    def test_safe_sandbox_creation_and_root(self):
        created = self.create()
        sandbox_dir = Path(created["canonical_path"])
        self.assertTrue(sandbox_dir.is_dir())
        self.assertTrue((sandbox_dir / MARKER_NAME).is_file())
        self.assertTrue(Path(created["profile_path"]).is_dir())
        self.assertNotEqual(sandbox_dir, self.manager.root)
        self.assertEqual(sandbox_dir.parent, self.manager.root)
        if not (os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS")):
            for home in real_home_paths():
                with self.assertRaises(ValueError):
                    sandbox_dir.resolve().relative_to(home)

    def test_safe_profile_initialization_and_repeat(self):
        created = self.create()
        profile = Path(created["profile_path"])
        marker = profile.parent / MARKER_NAME
        first = marker.read_text(encoding="utf-8")
        second = self.manager.create_profile()
        self.created.append(second["sandbox_id"])
        self.assertNotEqual(created["sandbox_id"], second["sandbox_id"])
        self.assertEqual(marker.read_text(encoding="utf-8"), first)
        self.assertTrue(Path(second["profile_path"]).is_dir())

    def test_safe_cleanup_and_double_cleanup(self):
        created = self.create()
        sandbox_id = created["sandbox_id"]
        target = Path(created["canonical_path"])
        result = self.manager.cleanup(sandbox_id)
        self.assertEqual(result["status"], "cleaned")
        self.assertFalse(target.exists())
        self.assertTrue(self.manager.root.exists())
        again = self.manager.cleanup(sandbox_id)
        self.assertEqual(again["status"], "already-absent")
        self.assertTrue(self.manager.root.exists())
        self.created.remove(sandbox_id)

    def test_unregistered_and_arbitrary_path_denied(self):
        with self.assertRaises(SandboxError):
            self.manager.cleanup("0" * 32)
        with self.assertRaises(SandboxError):
            self.manager.refuse_arbitrary_path(self.manager.root / "not-registered")
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "sandbox_manager.py"), "refuse-path", "--path", str(self.manager.root)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("DENIED", proc.stderr)

    def test_path_traversal_id_denied(self):
        with self.assertRaises(SandboxError):
            self.manager.cleanup("..\\..\\Windows")
        with self.assertRaises(SandboxError):
            self.manager.cleanup("../outside")

    def test_force_and_yes_do_not_bypass(self):
        created = self.create()
        marker = Path(created["canonical_path"]) / MARKER_NAME
        marker.unlink()
        with self.assertRaises(SandboxError):
            self.manager.cleanup(created["sandbox_id"], force=True, yes=True)
        self.assertTrue(Path(created["canonical_path"]).exists())
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "sandbox_manager.py"),
                "--force",
                "--yes",
                "cleanup",
                "--id",
                created["sandbox_id"],
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 2)
        marker.write_text(
            json.dumps(
                {
                    "schema": "harness-kit-sandbox/1",
                    "sandbox_id": created["sandbox_id"],
                    "canonical_path": created["canonical_path"],
                    "created_at": "restored-for-cleanup",
                }
            ),
            encoding="utf-8",
        )

    def test_missing_and_incorrect_marker_denied(self):
        created = self.create()
        sandbox_dir = Path(created["canonical_path"])
        marker = sandbox_dir / MARKER_NAME
        payload = json.loads(marker.read_text(encoding="utf-8"))
        original = marker.read_text(encoding="utf-8")
        marker.unlink()
        with self.assertRaises(SandboxError):
            self.manager.validate_cleanup(created["sandbox_id"])
        payload["sandbox_id"] = "deadbeef"
        marker.write_text(json.dumps(payload), encoding="utf-8")
        with self.assertRaises(SandboxError):
            self.manager.validate_cleanup(created["sandbox_id"])
        marker.write_text(original, encoding="utf-8")

    def test_invalid_ownership_metadata_denied(self):
        created = self.create()
        registry = load_registry(self.manager.root)
        registry["sandboxes"][created["sandbox_id"]]["canonical_path"] = str(self.manager.root)
        (self.manager.root / "sandbox-registry.json").write_text(json.dumps(registry), encoding="utf-8")
        with self.assertRaises(SandboxError):
            self.manager.cleanup(created["sandbox_id"])
        self.assertTrue(Path(created["canonical_path"]).exists())
        registry["sandboxes"][created["sandbox_id"]]["canonical_path"] = created["canonical_path"]
        (self.manager.root / "sandbox-registry.json").write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")

    def test_cleanup_after_injected_failure(self):
        created = self.create()
        marker = Path(created["canonical_path"]) / MARKER_NAME
        original = marker.read_text(encoding="utf-8")
        marker.unlink()
        with self.assertRaises(SandboxError):
            self.manager.cleanup(created["sandbox_id"])
        self.assertTrue(Path(created["canonical_path"]).exists())
        marker.write_text(original, encoding="utf-8")
        result = self.manager.cleanup(created["sandbox_id"])
        self.assertEqual(result["status"], "cleaned")
        self.created.remove(created["sandbox_id"])

    def test_sandbox_root_itself_is_never_cleaned(self):
        with self.assertRaises(SandboxError):
            self.manager.refuse_arbitrary_path(self.manager.root)
        self.assertTrue(self.manager.root.exists())

    def test_real_home_ancestor_root_and_repo_rejected(self):
        homes = real_home_paths()
        self.assertTrue(homes)
        with self.assertRaises(SafetyError):
            reject_cleanup_target(homes[0])
        with self.assertRaises(SafetyError):
            reject_cleanup_target(homes[0].parent)
        root = Path(homes[0].anchor)
        with self.assertRaises(SafetyError):
            reject_cleanup_target(root)
        with self.assertRaises(SafetyError):
            reject_cleanup_target(ROOT)
        with self.assertRaises(SandboxError):
            SandboxManager(homes[0])
        with self.assertRaises(SandboxError):
            SandboxManager(ROOT)

    def test_junction_escape_rejected(self):
        if os.name != "nt":
            self.skipTest("junctions are a Windows reparse point")
        created = self.create()
        sandbox_dir = Path(created["canonical_path"])
        outside = self.manager.root / f"escape-target-{created['sandbox_id']}"
        outside.mkdir()
        (outside / "keep.txt").write_text("keep\n", encoding="utf-8")
        moved = self.manager.root / f"moved-{created['sandbox_id']}"
        sandbox_dir.rename(moved)
        try:
            _make_junction(sandbox_dir, outside)
            with self.assertRaises(SandboxError):
                self.manager.cleanup(created["sandbox_id"])
            self.assertTrue((outside / "keep.txt").exists())
        finally:
            if sandbox_dir.exists() and sandbox_dir.is_junction():
                sandbox_dir.rmdir()
            if moved.exists() and not sandbox_dir.exists():
                moved.rename(sandbox_dir)
            if outside.exists():
                keep = outside / "keep.txt"
                if keep.exists():
                    keep.unlink()
                outside.rmdir()

    def test_symlink_escape_rejected(self):
        created = self.create()
        sandbox_dir = Path(created["canonical_path"])
        outside = self.manager.root / f"symlink-target-{created['sandbox_id']}"
        outside.mkdir()
        (outside / "keep.txt").write_text("keep\n", encoding="utf-8")
        moved = self.manager.root / f"moved-symlink-{created['sandbox_id']}"
        sandbox_dir.rename(moved)
        try:
            sandbox_dir.symlink_to(outside, target_is_directory=True)
        except OSError:
            if moved.exists() and not sandbox_dir.exists():
                moved.rename(sandbox_dir)
            keep = outside / "keep.txt"
            if keep.exists():
                keep.unlink()
            if outside.exists():
                outside.rmdir()
            self.skipTest("symlink creation is not permitted")
        try:
            with self.assertRaises(SandboxError):
                self.manager.cleanup(created["sandbox_id"])
            self.assertTrue((outside / "keep.txt").exists())
        finally:
            if sandbox_dir.exists() and sandbox_dir.is_symlink():
                sandbox_dir.unlink()
            if moved.exists() and not sandbox_dir.exists():
                moved.rename(sandbox_dir)
            keep = outside / "keep.txt"
            if keep.exists():
                keep.unlink()
            if outside.exists():
                outside.rmdir()


class PowerShellSafetyTests(unittest.TestCase):
    def test_home_aliases_are_case_insensitive(self):
        if os.name != "nt":
            self.skipTest("PowerShell automatic variables are a Windows check")
        script = ROOT / "tests" / "unit" / "check_powershell_home_alias.ps1"
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("HOME_ALIASES_EQUAL", proc.stdout)

    def test_python_home_and_userprofile_agree_on_windows(self):
        if os.name != "nt":
            self.skipTest("USERPROFILE comparison is Windows-specific")
        profile = os.environ.get("USERPROFILE")
        self.assertTrue(profile)
        self.assertEqual(Path(profile).resolve(), Path.home().resolve())


if __name__ == "__main__":
    unittest.main()
