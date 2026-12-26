import sys
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from sandbox_manager import SandboxError, SandboxManager  # noqa: E402


def manager() -> SandboxManager:
    return SandboxManager.from_environment()


@contextmanager
def disposable_profile():
    sandbox = manager()
    created = sandbox.create_profile()
    try:
        yield Path(created["profile_path"]), sandbox, created
    finally:
        try:
            sandbox.cleanup(created["sandbox_id"])
        except SandboxError:
            pass
