#!/usr/bin/env python3
"""Create, register, and clean disposable Gate-Keel test profiles.

Cleanup is allowed only for a registered child of the approved sandbox root.
A marker file alone is not enough. --force and --yes never bypass these checks.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from fs_safety import (  # noqa: E402
    SafetyError,
    is_relative_to,
    reject_cleanup_target,
    reject_unsafe_location,
    resolve_canonical,
)

MARKER_NAME = ".harness-kit-sandbox.json"
REGISTRY_NAME = "sandbox-registry.json"
REPORT_DIR_NAME = "reports"
SCHEMA = "harness-kit-sandbox/1"
DEFAULT_WINDOWS_ROOT = Path(r"D:\HarnessKit-TestSandboxes")
DEFAULT_POSIX_ROOT = Path("/var/tmp/HarnessKit-TestSandboxes")


class SandboxError(Exception):
    """Sandbox creation or cleanup was refused."""


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _rmtree_registered(target: Path) -> None:
    def _retry(func, path, _exc):
        os.chmod(path, stat.S_IWRITE)
        func(path)

    shutil.rmtree(target, onexc=_retry)


def _in_ci() -> bool:
    return bool(os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS") or os.environ.get("HARNESS_KIT_CI"))


def configured_test_root() -> Path:
    explicit = os.environ.get("HARNESS_KIT_TEST_ROOT")
    if explicit:
        return Path(explicit)
    if _in_ci():
        runner_temp = os.environ.get("RUNNER_TEMP") or os.environ.get("TMPDIR")
        if not runner_temp:
            raise SandboxError("CI test root is not configured: set HARNESS_KIT_TEST_ROOT or RUNNER_TEMP")
        return Path(runner_temp) / "HarnessKit-TestSandboxes"
    if os.name == "nt":
        return DEFAULT_WINDOWS_ROOT
    return DEFAULT_POSIX_ROOT


def verified_ci_temp() -> Path | None:
    if not _in_ci():
        return None
    runner_temp = os.environ.get("RUNNER_TEMP") or os.environ.get("TMPDIR")
    if not runner_temp:
        return None
    candidate = Path(runner_temp)
    if not candidate.is_absolute() or not candidate.exists() or not candidate.is_dir():
        return None
    return resolve_canonical(candidate)


def validate_test_root(root: Path | str, *, create: bool = False) -> Path:
    candidate = Path(root)
    if not candidate.is_absolute():
        raise SandboxError("sandbox root must be an absolute path")
    if create:
        candidate.mkdir(parents=True, exist_ok=True)
    if not candidate.exists():
        raise SandboxError(f"sandbox root does not exist: {candidate}")
    if not candidate.is_dir():
        raise SandboxError(f"sandbox root is not a directory: {candidate}")
    ci_temp = verified_ci_temp()
    allow_inside_home = False
    if ci_temp is not None:
        resolved_candidate = resolve_canonical(candidate)
        allow_inside_home = resolved_candidate == ci_temp or is_relative_to(resolved_candidate, ci_temp)
        if os.environ.get("HARNESS_KIT_TEST_ROOT"):
            explicit = resolve_canonical(os.environ["HARNESS_KIT_TEST_ROOT"])
            allow_inside_home = allow_inside_home or resolved_candidate == explicit or is_relative_to(
                resolved_candidate, explicit
            )
    try:
        canonical = reject_unsafe_location(
            candidate, purpose="sandbox root", allow_inside_home=allow_inside_home
        )
    except SafetyError as exc:
        raise SandboxError(str(exc)) from exc
    if canonical.parent == canonical:
        raise SandboxError("sandbox root must not be a filesystem root")
    return canonical


def _registry_path(root: Path) -> Path:
    return root / REGISTRY_NAME


def _empty_registry(root: Path) -> dict:
    return {"schema": SCHEMA, "root": str(root), "sandboxes": {}}


def load_registry(root: Path) -> dict:
    path = _registry_path(root)
    if not path.exists():
        return _empty_registry(root)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SandboxError("sandbox registry is not valid JSON") from exc
    if data.get("schema") != SCHEMA or not isinstance(data.get("sandboxes"), dict):
        raise SandboxError("sandbox registry ownership metadata is invalid")
    recorded_root = data.get("root")
    if recorded_root and resolve_canonical(recorded_root) != root:
        raise SandboxError("sandbox registry root does not match the approved root")
    return data


def save_registry(root: Path, data: dict) -> None:
    path = _registry_path(root)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _write_report(root: Path, name: str, lines: list[str]) -> Path:
    report_dir = root / REPORT_DIR_NAME
    report_dir.mkdir(parents=True, exist_ok=True)
    path = report_dir / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _marker_payload(sandbox_id: str, canonical: Path) -> dict:
    return {
        "schema": SCHEMA,
        "sandbox_id": sandbox_id,
        "canonical_path": str(canonical),
        "created_at": utc_now(),
    }


def read_marker(sandbox_dir: Path) -> dict:
    marker = sandbox_dir / MARKER_NAME
    if not marker.is_file():
        raise SandboxError(f"missing test identity marker: {marker}")
    try:
        data = json.loads(marker.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SandboxError("test identity marker is not valid JSON") from exc
    if data.get("schema") != SCHEMA or not data.get("sandbox_id") or not data.get("canonical_path"):
        raise SandboxError("test identity marker is incomplete")
    return data


class SandboxManager:
    def __init__(self, root: Path | str | None = None):
        chosen = Path(root) if root is not None else configured_test_root()
        self.root = validate_test_root(chosen, create=True)

    @classmethod
    def from_environment(cls) -> "SandboxManager":
        return cls()

    def create_profile(self, label: str | None = None) -> dict:
        sandbox_id = uuid.uuid4().hex
        name = f"hk-sandbox-{sandbox_id}"
        sandbox_dir = self.root / name
        if sandbox_dir.exists():
            raise SandboxError(f"sandbox path already exists: {sandbox_dir}")
        sandbox_dir.mkdir(parents=False)
        profile = sandbox_dir / "profile"
        profile.mkdir()
        canonical = resolve_canonical(sandbox_dir)
        if not is_relative_to(canonical, self.root) or canonical == self.root:
            raise SandboxError("created sandbox is not a child of the approved root")
        marker = _marker_payload(sandbox_id, canonical)
        (sandbox_dir / MARKER_NAME).write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
        registry = load_registry(self.root)
        registry["root"] = str(self.root)
        registry["sandboxes"][sandbox_id] = {
            "sandbox_id": sandbox_id,
            "label": label or "",
            "canonical_path": str(canonical),
            "profile_path": str(resolve_canonical(profile)),
            "status": "active",
            "created_at": marker["created_at"],
        }
        save_registry(self.root, registry)
        report = [
            "sandbox create",
            f"id {sandbox_id}",
            f"root {self.root}",
            f"canonical {canonical}",
            f"profile {profile}",
        ]
        report_path = _write_report(self.root, f"create-{sandbox_id}.txt", report)
        return {
            "sandbox_id": sandbox_id,
            "root": str(self.root),
            "canonical_path": str(canonical),
            "profile_path": str(profile),
            "report_path": str(report_path),
        }

    def _registered(self, sandbox_id: str) -> tuple[dict, dict]:
        if not sandbox_id or any(sep in sandbox_id for sep in ("/", "\\", "..")):
            raise SandboxError("sandbox id is incomplete or ambiguous")
        registry = load_registry(self.root)
        record = registry.get("sandboxes", {}).get(sandbox_id)
        if not record:
            raise SandboxError(f"unregistered sandbox id: {sandbox_id}")
        if record.get("sandbox_id") != sandbox_id:
            raise SandboxError("ownership metadata does not match the sandbox id")
        if not record.get("canonical_path"):
            raise SandboxError("ownership metadata is incomplete")
        return registry, record

    def validate_cleanup(self, sandbox_id: str) -> Path:
        registry, record = self._registered(sandbox_id)
        recorded = Path(record["canonical_path"])
        if not recorded.is_absolute():
            raise SandboxError("recorded sandbox path is not absolute")
        if not recorded.exists():
            if record.get("status") == "cleaned":
                return recorded
            raise SandboxError("registered sandbox path is missing")
        if recorded.is_symlink() or (hasattr(recorded, "is_junction") and recorded.is_junction()):
            raise SandboxError("sandbox path is a symlink or junction")
        try:
            canonical = reject_cleanup_target(recorded, allow_inside_home=True)
        except SafetyError as exc:
            raise SandboxError(str(exc)) from exc
        lexical = Path(os.path.abspath(recorded))
        if os.path.normcase(str(lexical)) != os.path.normcase(str(canonical)):
            raise SandboxError("sandbox path resolves through a symlink or junction")
        if canonical == self.root:
            raise SandboxError("refusing to clean the sandbox root")
        if not is_relative_to(canonical, self.root):
            raise SandboxError("sandbox path is outside the approved root")
        if canonical.parent != self.root:
            raise SandboxError("sandbox path is not a direct child of the approved root")
        recorded_canonical = Path(record["canonical_path"])
        if recorded_canonical.is_symlink() or (
            hasattr(recorded_canonical, "is_junction") and recorded_canonical.is_junction()
        ):
            raise SandboxError("recorded sandbox path is a symlink or junction")
        if resolve_canonical(record["canonical_path"]) != canonical:
            raise SandboxError("canonical path does not match ownership metadata")
        marker = read_marker(canonical)
        if marker.get("sandbox_id") != sandbox_id:
            raise SandboxError("marker sandbox id does not match the registered sandbox")
        marker_path = resolve_canonical(marker["canonical_path"])
        if marker_path != canonical:
            raise SandboxError("marker path does not match the canonical sandbox path")
        return canonical

    def cleanup(self, sandbox_id: str, *, force: bool = False, yes: bool = False) -> dict:
        # force and yes are accepted only so callers cannot invent a bypass flag.
        del force, yes
        registry, record = self._registered(sandbox_id)
        recorded = Path(record["canonical_path"])
        if record.get("status") == "cleaned" and not recorded.exists():
            lines = [
                "sandbox cleanup",
                f"id {sandbox_id}",
                "already absent",
            ]
            report_path = _write_report(self.root, f"cleanup-{sandbox_id}.txt", lines)
            return {"sandbox_id": sandbox_id, "status": "already-absent", "report_path": str(report_path)}
        target = self.validate_cleanup(sandbox_id)
        print(f"cleanup target: {target}", flush=True)
        _rmtree_registered(target)
        registry = load_registry(self.root)
        if sandbox_id in registry.get("sandboxes", {}):
            registry["sandboxes"][sandbox_id]["status"] = "cleaned"
            registry["sandboxes"][sandbox_id]["cleaned_at"] = utc_now()
            save_registry(self.root, registry)
        lines = [
            "sandbox cleanup",
            f"id {sandbox_id}",
            f"removed {target}",
            f"root kept {self.root}",
        ]
        report_path = _write_report(self.root, f"cleanup-{sandbox_id}.txt", lines)
        return {
            "sandbox_id": sandbox_id,
            "status": "cleaned",
            "removed": str(target),
            "report_path": str(report_path),
        }

    def refuse_arbitrary_path(self, path: Path | str) -> None:
        raise SandboxError(
            f"refusing cleanup of arbitrary path {path}; use a registered sandbox id"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage disposable Gate-Keel test sandboxes")
    parser.add_argument("--root", help="Approved sandbox root. Defaults to the configured test root.")
    parser.add_argument("--force", action="store_true", help="Ignored. Safety checks are never skipped.")
    parser.add_argument("--yes", action="store_true", help="Ignored. Safety checks are never skipped.")
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="Create a registered disposable profile")
    create.add_argument("--label", default="")
    cleanup = sub.add_parser("cleanup", help="Clean one registered sandbox")
    cleanup.add_argument("--id", required=True)
    sub.add_parser("validate-root", help="Validate the approved sandbox root")
    refuse = sub.add_parser("refuse-path", help="Always deny cleanup of a user-supplied path")
    refuse.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        manager = SandboxManager(args.root)
        if args.command == "validate-root":
            print(manager.root)
            return 0
        if args.command == "create":
            created = manager.create_profile(args.label or None)
            print(json.dumps(created, indent=2))
            return 0
        if args.command == "cleanup":
            result = manager.cleanup(args.id, force=args.force, yes=args.yes)
            print(json.dumps(result, indent=2))
            return 0
        if args.command == "refuse-path":
            manager.refuse_arbitrary_path(args.path)
        return 2
    except (SandboxError, SafetyError) as exc:
        print(f"DENIED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
