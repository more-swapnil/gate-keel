#!/usr/bin/env python3
"""Install, roll back, or uninstall Gate-Keel in a user home."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_RELATIVE_ROOTS = (".agents", ".cursor", ".harness-kit")
SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from fs_safety import SafetyError, is_filesystem_root, os_protected_roots, resolve_canonical  # noqa: E402
from kit_version import read_kit_version  # noqa: E402

KIT_VERSION = read_kit_version()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def parse_lock(path: Path) -> dict:
    """Parse the small lock.yaml subset used by this kit."""
    data: dict = {"sources": {}, "install": [], "restricted": []}
    current_source = None
    current_install = None
    section = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        if indent == 0 and line.endswith(":") and not line.startswith("-"):
            section = line[:-1]
            current_source = None
            current_install = None
            continue
        if indent == 0 and ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip().strip('"')
            section = None
            continue
        if section == "sources" and indent == 2 and line.endswith(":"):
            current_source = line[:-1]
            data["sources"][current_source] = {}
            continue
        if section == "sources" and current_source and indent >= 4 and ":" in line:
            key, value = line.split(":", 1)
            data["sources"][current_source][key.strip()] = value.strip().strip('"')
            continue
        if section in {"install", "restricted"} and indent == 2 and line.startswith("- source:"):
            current_install = {"source": line.split(":", 1)[1].strip(), "skills": []}
            data[section].append(current_install)
            continue
        if section in {"install", "restricted"} and current_install is not None and indent >= 4:
            if line.startswith("- "):
                current_install["skills"].append(line[2:].strip())
    return data


def restricted_skill_names(lock: dict) -> list[str]:
    return [skill for entry in lock.get("restricted") or [] for skill in entry.get("skills") or []]


def approved_skill_names(lock: dict) -> list[str]:
    return [skill for entry in lock.get("install") or [] for skill in entry.get("skills") or []]


def parse_security_register(path: Path) -> dict[str, dict[str, str]]:
    records: dict[str, dict[str, str]] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line.startswith("|") or line.startswith("| ---") or line.startswith("| Skill "):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 10:
            continue
        records[cells[0]] = {
            "repository": cells[1],
            "commit": cells[2].strip("`"),
            "license": cells[3],
            "scanner": cells[4],
            "findings": cells[5],
            "reviewDate": cells[6],
            "mitigations": cells[8],
            "status": cells[9],
        }
    return records


def format_restricted_skill(skill: str, lock: dict, register: dict[str, dict[str, str]]) -> str:
    source_name = None
    for entry in lock.get("restricted") or []:
        if skill in (entry.get("skills") or []):
            source_name = entry["source"]
            break
    source = lock["sources"].get(source_name or "", {})
    record = register.get(skill, {})
    repository = record.get("repository") or source.get("repository") or "unknown"
    commit = record.get("commit") if record.get("commit") and record.get("commit") != "same" else source.get("commit", "unknown")
    findings = record.get("findings") or record.get("scanner") or "see docs/SECURITY_STATUS.md"
    status = record.get("status") or "Restricted"
    return (
        f"Restricted skill: {skill}\n"
        f"  Source repository: {repository}\n"
        f"  Pinned commit: {commit}\n"
        f"  Security findings: {findings}\n"
        f"  Review status: {status}\n"
        f"  Installation implication: excluded from default install; requires explicit --accept-restricted {skill}"
    )


def validate_restricted_selection(lock: dict, accepted: list[str], include_restricted: bool) -> list[str]:
    restricted = restricted_skill_names(lock)
    approved = set(approved_skill_names(lock))
    selected = []
    for skill in accepted:
        if skill not in selected:
            selected.append(skill)
    if include_restricted and not selected:
        raise SystemExit(
            "--include-restricted is not blanket approval. "
            "Pass --accept-restricted <skill> for each Restricted skill after reviewing docs/SECURITY_STATUS.md."
        )
    unknown = [skill for skill in selected if skill not in restricted]
    if unknown:
        raise SystemExit("Unknown or non-restricted skill in --accept-restricted: " + ", ".join(unknown))
    overlap = [skill for skill in selected if skill in approved]
    if overlap:
        raise SystemExit("Approved skills do not use --accept-restricted: " + ", ".join(overlap))
    return selected


def skill_commands(lock: dict, accepted_restricted: list[str] | None = None) -> list[list[str]]:
    cli = lock.get("skillsCli", "1.12.2")
    commands = []
    accepted = set(accepted_restricted or [])
    entries = list(lock.get("install") or [])
    for entry in lock.get("restricted") or []:
        chosen = [skill for skill in entry.get("skills") or [] if skill in accepted]
        if chosen:
            entries.append({"source": entry["source"], "skills": chosen})
    for entry in entries:
        source = lock["sources"][entry["source"]]
        repo = f"{source['repository']}@{source['commit']}"
        cmd = ["npx", "-y", f"skills@{cli}", "add", repo, "-g", "-a", "cursor", "-y", "--copy"]
        for skill in entry["skills"]:
            cmd.extend(["--skill", skill])
        commands.append(cmd)
    return commands


def find_python() -> str:
    for name in ("python3", "python"):
        path = shutil.which(name)
        if not path:
            continue
        try:
            proc = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=5)
        except OSError:
            continue
        output = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode == 0 and "Python 3" in output:
            return str(Path(path).resolve())
    raise SystemExit("Install Python 3 first.")


def kit_state(home: Path) -> Path:
    return home / ".harness-kit"


def manifest_path(home: Path) -> Path:
    return kit_state(home) / "manifest.json"


def load_manifest(home: Path) -> dict:
    path = manifest_path(home)
    if not path.exists():
        return {"version": KIT_VERSION, "files": {}, "skills": []}
    return json.loads(path.read_text(encoding="utf-8"))


def is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def safe_dest(home: Path, dest: Path) -> Path:
    home = home.resolve()
    dest = dest if dest.is_absolute() else home / dest
    current = dest
    while True:
        if current.exists() and current.is_symlink():
            target = current.resolve()
            if current == dest:
                raise SystemExit(f"Refusing to write through symlink: {current} -> {target}")
            if not is_relative_to(target, home):
                raise SystemExit(f"Refusing symlink escape: {current} -> {target}")
        if current == home or current.parent == current:
            break
        current = current.parent
    resolved_parent = dest.parent.resolve()
    candidate = resolved_parent / dest.name
    if not is_relative_to(candidate, home) and candidate != home:
        raise SystemExit(f"Refusing path outside installation home: {dest}")
    relative = candidate.relative_to(home)
    if not relative.parts or relative.parts[0] not in ALLOWED_RELATIVE_ROOTS:
        raise SystemExit(f"Refusing write outside approved directories: {dest}")
    return candidate


class InstallError(Exception):
    pass


class Session:
    def __init__(self, home: Path, dry_run: bool, approve_conflicts: bool, fail_after: int | None):
        self.home = home.resolve()
        self.dry_run = dry_run
        self.approve_conflicts = approve_conflicts
        self.fail_after = fail_after
        self.report: list[str] = []
        self.writes = 0
        self.journal = {"id": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"), "actions": []}
        self.manifest = load_manifest(self.home)
        self.conflicts: list[str] = []
        self.user_owned_conflicts: list[str] = []

    def planned_files(self) -> list[tuple[Path, Path, str]]:
        items: list[tuple[Path, Path, str]] = []
        for src_root, dest_root in (
            (ROOT / "skills" / "deliver", self.home / ".agents" / "skills" / "deliver"),
            (ROOT / "skills" / "new-project", self.home / ".agents" / "skills" / "new-project"),
            (ROOT / "integrations" / "skills", self.home / ".agents" / "skills" / "deliver" / "integrations" / "skills"),
        ):
            for file in src_root.rglob("*"):
                if file.is_file():
                    items.append((file, dest_root / file.relative_to(src_root), "managed"))
        for file in sorted((ROOT / "agents").glob("*.md")):
            items.append((file, self.home / ".cursor" / "agents" / file.name, "managed"))
        items.append((ROOT / "hooks" / "guard.py", self.home / ".cursor" / "hooks" / "guard.py", "managed"))
        return items

    def classify(self, dest: Path, new_bytes: bytes) -> str:
        key = str(dest)
        recorded = self.manifest.get("files", {}).get(key)
        if not dest.exists():
            return "new"
        current = dest.read_bytes()
        if current == new_bytes:
            return "unchanged"
        if recorded and recorded.get("sha256") == sha256_bytes(current):
            return "update"
        if recorded:
            return "modified-managed"
        return "user-owned"

    def collect_conflicts(self, planned: list[tuple[Path, Path, str]], hooks_bytes: bytes) -> None:
        for src, dest, _ownership in planned:
            dest = safe_dest(self.home, dest)
            status = self.classify(dest, src.read_bytes())
            if status in {"modified-managed", "user-owned"}:
                diff = "".join(
                    difflib.unified_diff(
                        dest.read_text(encoding="utf-8", errors="replace").splitlines(True),
                        src.read_text(encoding="utf-8", errors="replace").splitlines(True),
                        fromfile=str(dest),
                        tofile=str(src),
                    )
                )
                item = f"{status}: {dest}\n{diff}"
                if status == "user-owned":
                    self.user_owned_conflicts.append(item)
                self.conflicts.append(item)
        hooks_dest = safe_dest(self.home, self.home / ".cursor" / "hooks.json")
        if hooks_dest.exists():
            recorded = self.manifest.get("files", {}).get(str(hooks_dest))
            current = hooks_dest.read_bytes()
            if recorded and recorded.get("sha256") != sha256_bytes(current) and current != hooks_bytes:
                self.conflicts.append(f"modified-managed: {hooks_dest}")

    def backup_file(self, dest: Path) -> str | None:
        if not dest.exists():
            return None
        backup_dir = kit_state(self.home) / "backups" / self.journal["id"]
        backup = backup_dir / dest.relative_to(self.home)
        if not self.dry_run:
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, backup)
        return str(backup)

    def write_bytes(self, dest: Path, data: bytes, source: str, ownership: str) -> None:
        dest = safe_dest(self.home, dest)
        status = self.classify(dest, data)
        if status == "unchanged":
            self.report.append(f"unchanged {dest}")
            self.manifest.setdefault("files", {})[str(dest)] = {
                "destination": str(dest),
                "source": source,
                "sha256": sha256_bytes(data),
                "installedVersion": KIT_VERSION,
                "ownership": ownership,
                "backup": self.manifest.get("files", {}).get(str(dest), {}).get("backup"),
            }
            return
        backup = self.backup_file(dest) if dest.exists() else None
        self.report.append(f"write {dest}")
        if backup:
            self.report.append(f"backup {dest} -> {backup}")
        if not self.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            self.journal["actions"].append(
                {"path": str(dest), "existed": backup is not None, "backup": backup}
            )
            self.writes += 1
            if self.fail_after is not None and self.writes >= self.fail_after:
                raise InstallError(f"Injected failure after {self.writes} writes")
        self.manifest.setdefault("files", {})[str(dest)] = {
            "destination": str(dest),
            "source": source,
            "sha256": sha256_bytes(data),
            "installedVersion": KIT_VERSION,
            "ownership": ownership,
            "backup": backup,
        }

    def restore_journal(self) -> None:
        for action in reversed(self.journal["actions"]):
            path = Path(action["path"])
            if action["existed"] and action["backup"]:
                shutil.copy2(action["backup"], path)
            elif path.exists() and path.is_file():
                path.unlink()
            remove_empty_parents(self.home, path, self.report)
        self.report.append("restored files from failed installation")


def hook_command(python_exe: str, guard: Path) -> str:
    return f'"{python_exe}" "{guard}"'


def build_hooks(home: Path, python_exe: str, existing: dict | None) -> dict:
    guard = safe_dest(home, home / ".cursor" / "hooks" / "guard.py")
    command = hook_command(python_exe, guard)
    incoming = {
        "beforeShellExecution": [{"command": command, "failClosed": True, "timeout": 10}],
        "beforeReadFile": [{"command": command, "failClosed": True, "timeout": 10}],
    }
    current = existing or {"version": 1, "hooks": {}}
    current.setdefault("version", 1)
    current.setdefault("hooks", {})
    for event, items in incoming.items():
        have = current["hooks"].setdefault(event, [])
        for item in items:
            if item not in have:
                # replace older harness commands that pointed at python3 ./hooks/guard.py
                have[:] = [entry for entry in have if "guard.py" not in str(entry.get("command", ""))]
                have.append(item)
    return current


def install_skills(
    home: Path,
    lock: dict,
    dry_run: bool,
    report: list[str],
    accepted_restricted: list[str] | None = None,
) -> list[str]:
    if shutil.which("npx") is None:
        raise SystemExit("Install Node.js first.")
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    installed = []
    accepted = list(accepted_restricted or [])
    restricted = restricted_skill_names(lock)
    register = parse_security_register(ROOT / "docs" / "SECURITY_STATUS.md")
    report.append("Restricted skills require individual explicit acceptance.")
    for skill in restricted:
        report.append(format_restricted_skill(skill, lock, register))
    skipped = [skill for skill in restricted if skill not in accepted]
    if skipped:
        report.append("skipping restricted skills: " + ", ".join(skipped))
    if accepted:
        report.append("accepted restricted skills: " + ", ".join(accepted))
    for cmd in skill_commands(lock, accepted_restricted=accepted):
        report.append("run " + " ".join(cmd))
        if not dry_run:
            subprocess.run(cmd, check=True, env=env, shell=os.name == "nt")
        installed.extend(cmd[cmd.index("--skill") + 1 :: 2])
    return installed


def save_json(path: Path, data: dict, dry_run: bool) -> None:
    if dry_run:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def validate_install_home(home: Path) -> Path:
    """Installation may target a user profile. That does not authorize recursive cleanup."""
    if not Path(home).is_absolute():
        raise SystemExit("Installation home must be an absolute path.")
    resolved = Path(home).resolve()
    if is_filesystem_root(resolved):
        raise SystemExit(f"Refusing filesystem root as installation home: {resolved}")
    if resolved == ROOT.resolve():
        raise SystemExit(f"Refusing repository root as installation home: {resolved}")
    try:
        canonical = resolve_canonical(resolved)
    except SafetyError as exc:
        raise SystemExit(str(exc)) from exc
    for protected in os_protected_roots():
        if canonical == protected:
            raise SystemExit(f"Refusing operating system directory as installation home: {canonical}")
    return canonical


def do_install(args: argparse.Namespace) -> int:
    home = validate_install_home(Path(args.home))
    session = Session(home, args.dry_run, args.approve_conflicts, args.fail_after)
    lock = parse_lock(ROOT / "integrations" / "skills" / "lock.yaml")
    accepted_restricted = validate_restricted_selection(
        lock, list(args.accept_restricted or []), args.include_restricted
    )
    python_exe = find_python()
    planned = session.planned_files()
    hooks_dest = safe_dest(home, home / ".cursor" / "hooks.json")
    existing_hooks = json.loads(hooks_dest.read_text(encoding="utf-8")) if hooks_dest.exists() else None
    merged_hooks = build_hooks(home, python_exe, existing_hooks)
    hooks_bytes = (json.dumps(merged_hooks, indent=2) + "\n").encode("utf-8")
    session.collect_conflicts(planned, hooks_bytes)
    if session.user_owned_conflicts:
        print("conflict: user-owned files are never overwritten.")
        for item in session.user_owned_conflicts:
            print(item)
        return 2
    if session.conflicts and not args.approve_conflicts:
        print("conflict: installation stopped. Re-run with --approve-conflicts after reviewing.")
        for item in session.conflicts:
            print(item)
        return 2
    previous_manifest = load_manifest(home) if manifest_path(home).exists() else None
    try:
        for src, dest, ownership in planned:
            session.write_bytes(dest, src.read_bytes(), str(src.relative_to(ROOT)).replace("\\", "/"), ownership)
        session.write_bytes(hooks_dest, hooks_bytes, "generated:hooks.json", "shared")
        if not args.skip_skills:
            session.manifest["skills"] = install_skills(
                home, lock, args.dry_run, session.report, accepted_restricted=accepted_restricted
            )
        if not args.dry_run:
            save_json(
                kit_state(home) / "previous-manifest.json",
                {"existed": previous_manifest is not None, "manifest": previous_manifest},
                False,
            )
            save_json(manifest_path(home), session.manifest, False)
            save_json(kit_state(home) / "journal" / f"{session.journal['id']}.json", session.journal, False)
            (kit_state(home) / "last-journal.txt").write_text(session.journal["id"], encoding="utf-8")
    except Exception as exc:
        if not args.dry_run:
            session.restore_journal()
            if previous_manifest is None and manifest_path(home).exists():
                manifest_path(home).unlink()
            elif previous_manifest is not None:
                save_json(manifest_path(home), previous_manifest, False)
        print(f"installation failed: {exc}")
        for line in session.report:
            print(line)
        return 1
    print("Gate-Keel install" + (" (dry run)" if args.dry_run else ""))
    for line in session.report:
        print(line)
    print("Done. Restart the app, open a repo, and run /new-project.")
    return 0


def latest_journal(home: Path) -> dict:
    marker = kit_state(home) / "last-journal.txt"
    if not marker.exists():
        raise SystemExit("No installation journal to roll back.")
    journal_id = marker.read_text(encoding="utf-8").strip()
    path = kit_state(home) / "journal" / f"{journal_id}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def do_rollback(args: argparse.Namespace) -> int:
    home = validate_install_home(Path(args.home))
    journal = latest_journal(home)
    report = ["Gate-Keel rollback"]
    for action in reversed(journal["actions"]):
        path = safe_dest(home, Path(action["path"]))
        if action["existed"] and action["backup"]:
            shutil.copy2(action["backup"], path)
            report.append(f"restored {path}")
        elif path.exists() and path.is_file():
            path.unlink()
            report.append(f"removed {path}")
        remove_empty_parents(home, path, report)
    previous = kit_state(home) / "previous-manifest.json"
    if previous.exists():
        payload = json.loads(previous.read_text(encoding="utf-8"))
        if payload.get("existed") and payload.get("manifest") is not None:
            save_json(manifest_path(home), payload["manifest"], False)
            report.append("restored previous manifest")
        elif manifest_path(home).exists():
            manifest_path(home).unlink()
            report.append("removed manifest from rolled-back first install")
    print("\n".join(report))
    return 0


def remove_empty_parents(home: Path, path: Path, report: list[str]) -> None:
    home = home.resolve()
    current = path.parent.resolve()
    allowed = {(home / name).resolve() for name in ALLOWED_RELATIVE_ROOTS}
    while current != home and is_relative_to(current, home):
        if current in allowed:
            break
        try:
            next(current.iterdir())
            break
        except StopIteration:
            current.rmdir()
            report.append(f"removed empty directory {current}")
            current = current.parent
        except OSError:
            break


def prune_unneeded_backups(home: Path, report: list[str]) -> None:
    backups = kit_state(home) / "backups"
    if not backups.exists():
        return
    for path in sorted(backups.rglob("*"), reverse=True):
        if path.is_file():
            path.unlink()
            report.append(f"removed backup artifact {path}")
        elif path.is_dir():
            try:
                path.rmdir()
            except OSError:
                pass
    if backups.exists():
        try:
            backups.rmdir()
            report.append(f"removed empty directory {backups}")
        except OSError:
            report.append(f"kept backup directory with remaining files {backups}")


def do_uninstall(args: argparse.Namespace) -> int:
    home = validate_install_home(Path(args.home))
    manifest = load_manifest(home)
    report = [
        "Gate-Keel uninstall",
        "uninstall removes managed files only; it never recursively deletes the installation home",
    ]
    remaining = {}
    for dest_str, meta in list(manifest.get("files", {}).items()):
        dest = Path(dest_str)
        if not dest.exists():
            report.append(f"already absent {dest}")
            continue
        if meta.get("ownership") == "shared" and dest.name == "hooks.json":
            current = json.loads(dest.read_text(encoding="utf-8"))
            for event in ("beforeShellExecution", "beforeReadFile"):
                items = current.get("hooks", {}).get(event, [])
                current["hooks"][event] = [
                    item for item in items if "guard.py" not in str(item.get("command", ""))
                ]
                if not current["hooks"][event]:
                    current["hooks"].pop(event, None)
            dest.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")
            report.append(f"removed harness hook entries from {dest}")
            remaining[dest_str] = meta
            continue
        current_hash = sha256(dest)
        if current_hash != meta.get("sha256"):
            report.append(f"preserved modified file {dest}")
            remaining[dest_str] = meta
            continue
        safe_dest(home, dest)
        dest.unlink()
        report.append(f"removed {dest}")
        remove_empty_parents(home, dest, report)
    manifest["files"] = remaining
    if args.remove_skills:
        if not args.approve_conflicts and not args.yes:
            print("Skill removal needs --remove-skills and --yes.")
            return 2
        env = os.environ.copy()
        env["HOME"] = str(home)
        env["USERPROFILE"] = str(home)
        skills = manifest.get("skills") or []
        if skills:
            cmd = ["npx", "-y", "skills@1.12.2", "remove", "-g", "-y", *skills]
            report.append("run " + " ".join(cmd))
            subprocess.run(cmd, check=False, env=env, shell=os.name == "nt")
    else:
        report.append("external skills left in place; pass --remove-skills --yes to remove recorded skills")
    if remaining:
        save_json(manifest_path(home), manifest, False)
        report.append("kept manifest entries for preserved files")
    else:
        prune_unneeded_backups(home, report)
        if manifest_path(home).exists():
            manifest_path(home).unlink()
            report.append("removed manifest")
    report_path = kit_state(home) / "uninstall-report.txt"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    report.append(f"wrote {report_path}")
    print("\n".join(report))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Install Gate-Keel into a user account")
    parser.add_argument("--home", default=str(Path.home()), help="Target home directory")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-skills", action="store_true")
    parser.add_argument("--approve-conflicts", action="store_true")
    parser.add_argument("--fail-after", type=int, default=None)
    parser.add_argument("--rollback", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--remove-skills", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--include-restricted",
        action="store_true",
        help="Rejected as blanket approval. Name each Restricted skill with --accept-restricted. --yes cannot bypass this.",
    )
    parser.add_argument(
        "--accept-restricted",
        action="append",
        default=[],
        metavar="SKILL",
        help="Install one Restricted skill after explicit human acceptance. Repeat for each skill.",
    )
    parser.add_argument("--version", action="store_true")
    args = parser.parse_args()
    if args.version:
        print(KIT_VERSION)
        return 0
    if args.force:
        print("--force is not supported and cannot bypass safety checks.")
        return 2
    if args.rollback:
        return do_rollback(args)
    if args.uninstall:
        return do_uninstall(args)
    try:
        return do_install(args)
    except SystemExit as exc:
        if isinstance(exc.code, str):
            print(exc.code)
            return 2
        raise


if __name__ == "__main__":
    sys.exit(main())
