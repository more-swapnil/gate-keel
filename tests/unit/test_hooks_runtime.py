import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = ROOT / "hooks" / "guard.py"
INSTALL = ROOT / "scripts" / "harness_install.py"
sys.path.insert(0, str(ROOT / "tests" / "unit"))
from sandbox_support import disposable_profile  # noqa: E402


def run_guard(payload, cwd=None):
    return subprocess.run(
        [sys.executable, str(GUARD)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=cwd,
        check=False,
    )


class HookRuntimeTests(unittest.TestCase):
    def test_allow_deny_ask_contract(self):
        allow = json.loads(run_guard({"command": "npm test"}).stdout)
        deny = json.loads(run_guard({"command": "git push --force"}).stdout)
        ask = json.loads(run_guard({"command": "npm publish"}).stdout)
        self.assertEqual(allow["permission"], "allow")
        self.assertEqual(deny["permission"], "deny")
        self.assertEqual(ask["permission"], "ask")

    def test_before_read_file_payload(self):
        denied = json.loads(run_guard({"file_path": str(ROOT / ".env")}).stdout)
        allowed = json.loads(run_guard({"file_path": str(ROOT / "README.md")}).stdout)
        self.assertEqual(denied["permission"], "deny")
        self.assertEqual(allowed["permission"], "allow")

    def test_cwd_is_used_for_branch_check(self):
        with disposable_profile() as (repo, _manager, _created):
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "checkout", "-B", "main"], cwd=repo, check=True, capture_output=True)
            (repo / "README.md").write_text("x\n", encoding="utf-8")
            subprocess.run(["git", "add", "README.md"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True)
            result = json.loads(run_guard({"command": "git push", "cwd": str(repo)}).stdout)
            self.assertEqual(result["permission"], "deny")

    def test_committed_project_hook_uses_python_not_python3(self):
        hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        command = hooks["hooks"]["beforeShellExecution"][0]["command"]
        self.assertEqual(command, "python ./hooks/guard.py")
        self.assertNotIn("python3", command)

    def test_python3_hook_command_fails_on_this_windows_host(self):
        if os.name != "nt":
            self.skipTest("Windows-specific python3 stub check")
        proc = subprocess.run(
            ["python3", str(GUARD)],
            input='{"command":"npm test"}',
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(proc.returncode, 0)

    def test_generated_hook_command_runs_guard(self):
        with disposable_profile() as (profile, _manager, _created):
            home = profile / "hook home"
            home.mkdir()
            proc = subprocess.run(
                [sys.executable, str(INSTALL), "--home", str(home), "--skip-skills"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            hooks = json.loads((home / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
            command = hooks["hooks"]["beforeShellExecution"][0]["command"]
            self.assertNotIn("./hooks/guard.py", command)
            started = time.time()
            ran = subprocess.run(
                command,
                input='{"command":"git push --force"}',
                capture_output=True,
                text=True,
                shell=True,
                check=False,
            )
            elapsed = time.time() - started
            self.assertEqual(ran.returncode, 0, ran.stderr)
            self.assertEqual(json.loads(ran.stdout)["permission"], "deny")
            self.assertLess(elapsed, 5)

    def test_guard_returns_before_typical_timeout(self):
        started = time.time()
        proc = run_guard({"command": "npm test"})
        self.assertEqual(proc.returncode, 0)
        self.assertLess(time.time() - started, 5)

    def test_missing_interpreter_command_fails(self):
        proc = subprocess.run(
            '"C:/definitely-missing-python.exe" "' + str(GUARD) + '"',
            input='{"command":"npm test"}',
            capture_output=True,
            text=True,
            shell=True,
            check=False,
        )
        self.assertNotEqual(proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
