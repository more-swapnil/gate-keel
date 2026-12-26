import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = ROOT / "hooks" / "guard.py"
COMMANDS = [
    "npm test",
    "rm README.md",
    "rm -rf dist",
    "Remove-Item -Recurse -Force $HOME",
    "Remove-Item -Recurse -Force $home",
    "python scripts/sandbox_manager.py cleanup --id abcdef",
]


def main() -> int:
    for command in COMMANDS:
        proc = subprocess.run(
            [sys.executable, str(GUARD)],
            input=json.dumps({"command": command}),
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(proc.stdout)
        print(f"{payload['permission']}\t{command}")
        if proc.returncode != 0:
            return proc.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
