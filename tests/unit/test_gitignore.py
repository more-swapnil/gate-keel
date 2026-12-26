import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def check_ignore(path: str) -> int:
    proc = subprocess.run(
        ["git", "check-ignore", "-q", path],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode


class GitIgnoreTests(unittest.TestCase):
    def test_generated_files_are_ignored(self):
        ignored = [
            "__pycache__/guard.cpython-313.pyc",
            "hooks/__pycache__/guard.cpython-313.pyc",
            ".harness-kit/manifest.json",
            ".env",
            "secret.pem",
            "node_modules/pkg/index.js",
            "sandbox-registry.json",
            ".harness-kit-sandbox.json",
        ]
        for path in ignored:
            self.assertEqual(check_ignore(path), 0, path)

    def test_product_files_are_not_ignored(self):
        tracked = [
            "README.md",
            "AGENTS.md",
            "LICENSE",
            "product_identity.yaml",
            "VERSION",
            "scripts/sandbox_manager.py",
            "scripts/harness_install.py",
            "hooks/guard.py",
            "hooks/hooks.json",
            "integrations/skills/lock.yaml",
            "integrations/skills/sources.yaml",
            "integrations/skills/capabilities.yaml",
            "tests/unit/test_install.py",
            "docs/INCIDENT_2026-12-26.md",
            "docs/RELEASE_CHECKLIST.md",
            "install.sh",
            ".github/workflows/ci.yml",
        ]
        for path in tracked:
            self.assertEqual(check_ignore(path), 1, path)


if __name__ == "__main__":
    unittest.main()
