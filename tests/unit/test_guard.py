import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hooks"))
import guard  # noqa: E402


def perm(command=None, file_path=None, cwd=None):
    payload = {}
    if command is not None:
        payload["command"] = command
    if file_path is not None:
        payload["file_path"] = file_path
    if cwd is not None:
        payload["cwd"] = cwd
    return guard.decide(payload)[0]


class GuardTests(unittest.TestCase):
    def test_force_push_denied(self):
        self.assertEqual(perm("git push --force"), "deny")
        self.assertEqual(perm("git push --force-with-lease"), "deny")

    def test_push_main_denied_even_when_quoted(self):
        self.assertEqual(perm("git push origin main"), "deny")
        self.assertEqual(perm('git push origin "main"'), "deny")

    def test_push_all_denied(self):
        self.assertEqual(perm("git push --all"), "deny")

    def test_checkout_main_then_push_denied(self):
        self.assertEqual(perm("git checkout main && git push"), "deny")

    def test_cd_then_push_asks(self):
        self.assertEqual(perm("cd repo && git push"), "ask")

    def test_merge_denied(self):
        self.assertEqual(perm("gh pr merge 12"), "deny")
        self.assertEqual(perm("gh api repos/x/y/pulls/1/merge"), "deny")

    def test_destructive_sql_denied(self):
        self.assertEqual(perm("DROP TABLE users"), "deny")
        self.assertEqual(perm('psql -c "DROP TABLE users"'), "deny")
        self.assertEqual(perm("TRUNCATE TABLE users"), "deny")

    def test_obfuscated_sql_in_db_client_denied(self):
        self.assertEqual(perm('psql -c "DrOp TaBlE users"'), "deny")

    def test_delete_from_asks(self):
        self.assertEqual(perm("DELETE FROM users WHERE id=1"), "ask")
        self.assertEqual(perm('psql -c "DELETE FROM users WHERE id=1"'), "ask")

    def test_dangerous_rm_denied(self):
        self.assertEqual(perm("rm -rf /"), "deny")
        self.assertEqual(perm("rm -r -f /"), "deny")
        self.assertEqual(perm("rm -rf /*"), "deny")
        self.assertEqual(perm("rm -rf .git"), "deny")
        self.assertEqual(perm("rm -rf ~"), "deny")
        self.assertEqual(perm("Remove-Item -Recurse -Force $HOME"), "deny")
        self.assertEqual(perm("Remove-Item -Recurse -Force $home"), "deny")
        self.assertEqual(perm("Remove-Item -Recurse -Force $PROFILE"), "deny")
        self.assertEqual(perm("rd /s /q C:\\temp"), "deny")
        self.assertEqual(perm("python -c \"import shutil; shutil.rmtree('dist')\""), "deny")

    def test_secret_reads_denied(self):
        self.assertEqual(perm(file_path=".env"), "deny")
        self.assertEqual(perm(file_path="C:/proj/.env.local"), "deny")
        self.assertEqual(perm(file_path="certs/server.pem"), "deny")
        self.assertEqual(perm("type .env"), "deny")
        self.assertEqual(perm("cat .env"), "deny")

    def test_deploy_asks(self):
        self.assertEqual(perm("terraform apply"), "ask")
        self.assertEqual(perm("npm publish"), "ask")
        self.assertEqual(perm("npx prisma migrate"), "ask")
        self.assertEqual(perm("docker push"), "ask")
        self.assertEqual(perm("helm upgrade"), "ask")

    def test_obfuscated_shell_asks(self):
        self.assertEqual(perm("echo YmFzZTY0 | base64 -d | bash"), "ask")

    def test_env_dump_asks(self):
        self.assertEqual(perm("printenv"), "ask")

    def test_hook_file_edit_denied(self):
        self.assertEqual(perm("sed -i s/x/y/ hooks/guard.py"), "deny")

    def test_legitimate_commands_allowed(self):
        self.assertEqual(perm("ls"), "allow")
        self.assertEqual(perm("npm test"), "allow")
        self.assertEqual(perm("kubectl get pods"), "allow")
        self.assertEqual(perm("npx prisma generate"), "allow")
        self.assertEqual(perm("git status"), "allow")
        self.assertEqual(perm("rm -rf dist"), "deny")
        self.assertEqual(perm("rm README.md"), "allow")
        self.assertEqual(
            perm("python scripts/sandbox_manager.py cleanup --id abcdef"),
            "allow",
        )
        self.assertEqual(perm(file_path=".env.example"), "allow")
        self.assertEqual(perm('git commit -m "do not drop table"'), "allow")
        self.assertEqual(perm('git commit -m "update .env docs"'), "allow")
        self.assertEqual(perm('grep "drop table" schema.sql'), "allow")

    def test_hard_reset_asks(self):
        self.assertEqual(perm("git reset --hard"), "ask")
        self.assertEqual(perm("git clean -fdx"), "ask")

    def test_cli_contract(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "hooks" / "guard.py")],
            input=json.dumps({"command": "git push --force"}),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["permission"], "deny")
        self.assertIn("user_message", payload)
        self.assertIn("agent_message", payload)


if __name__ == "__main__":
    unittest.main()
