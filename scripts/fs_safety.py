#!/usr/bin/env python3
"""Filesystem path checks shared by the sandbox manager and installer."""
from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


class SafetyError(Exception):
    """A path failed a deterministic safety check."""


def _norm_key(path: Path) -> str:
    text = str(path)
    return text.casefold() if os.name == "nt" else text


def resolve_canonical(path: Path | str) -> Path:
    raw = Path(path)
    text = str(raw).strip()
    if not text or text in {".", ".."}:
        raise SafetyError("ambiguous or incomplete path")
    if not raw.is_absolute():
        raise SafetyError("path must be absolute")
    try:
        return raw.resolve()
    except OSError as exc:
        raise SafetyError(f"could not resolve path: {exc}") from exc


def real_home_paths() -> list[Path]:
    """Return canonical real-profile paths from the environment. Does not list profile contents."""
    candidates: list[Path] = []
    for key in ("USERPROFILE", "HOME"):
        value = os.environ.get(key)
        if value and Path(value).is_absolute():
            candidates.append(Path(value))
    try:
        home = Path.home()
        if home.is_absolute():
            candidates.append(home)
    except RuntimeError:
        pass
    resolved: list[Path] = []
    seen: set[str] = set()
    for path in candidates:
        try:
            canon = path.resolve()
        except OSError:
            canon = path
        key = _norm_key(canon)
        if key not in seen:
            seen.add(key)
            resolved.append(canon)
    return resolved


def is_filesystem_root(path: Path) -> bool:
    resolved = path if path.is_absolute() else path.resolve()
    return resolved.parent == resolved


def os_protected_roots() -> list[Path]:
    roots: list[Path] = []
    if os.name == "nt":
        windir = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
        for value in (
            windir,
            os.environ.get("ProgramFiles"),
            os.environ.get("ProgramFiles(x86)"),
            os.environ.get("ProgramData"),
            r"C:\Windows",
            r"C:\Program Files",
            r"C:\Program Files (x86)",
        ):
            if value:
                roots.append(Path(value))
        for home in real_home_paths():
            roots.append(home.parent)
    else:
        roots.extend(
            Path(item)
            for item in ("/bin", "/sbin", "/usr", "/etc", "/var", "/opt", "/lib", "/lib64", "/System", "/private")
        )
    resolved: list[Path] = []
    seen: set[str] = set()
    for path in roots:
        try:
            canon = path.resolve()
        except OSError:
            canon = path
        key = _norm_key(canon)
        if key not in seen:
            seen.add(key)
            resolved.append(canon)
    return resolved


def is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def reject_unsafe_location(path: Path, *, purpose: str, allow_inside_home: bool = False) -> Path:
    """Reject roots, the real profile, its ancestors, OS dirs, and the repository."""
    canonical = resolve_canonical(path)
    if is_filesystem_root(canonical):
        raise SafetyError(f"{purpose}: filesystem root is not allowed: {canonical}")
    repo = REPO_ROOT.resolve()
    if _norm_key(canonical) == _norm_key(repo) or is_relative_to(canonical, repo):
        raise SafetyError(f"{purpose}: repository path is not allowed: {canonical}")
    for home in real_home_paths():
        if _norm_key(canonical) == _norm_key(home):
            raise SafetyError(f"{purpose}: real user profile is not allowed: {canonical}")
        if _norm_key(canonical) == _norm_key(home.parent) or is_relative_to(home, canonical):
            raise SafetyError(f"{purpose}: ancestor of the real user profile is not allowed: {canonical}")
        if is_relative_to(canonical, home) and not allow_inside_home:
            raise SafetyError(f"{purpose}: path inside the real user profile is not allowed: {canonical}")
    for protected in os_protected_roots():
        if _norm_key(canonical) == _norm_key(protected) or is_relative_to(canonical, protected):
            raise SafetyError(f"{purpose}: operating system directory is not allowed: {canonical}")
    return canonical


def reject_cleanup_target(path: Path | str, *, allow_inside_home: bool = False) -> Path:
    """Cleanup targets must survive every location check. --force cannot skip this."""
    return reject_unsafe_location(Path(path), purpose="cleanup", allow_inside_home=allow_inside_home)
