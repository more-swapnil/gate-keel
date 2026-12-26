#!/usr/bin/env python3
"""Install Harness Kit into a user home. Safe to re-run. Does not uninstall."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def parse_lock(path: Path) -> dict:
    """Parse the small lock.yaml subset used by this kit."""
    data: dict = {"sources": {}, "install": []}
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
        if section == "install" and indent == 2 and line.startswith("- source:"):
            current_install = {"source": line.split(":", 1)[1].strip(), "skills": []}
            data["install"].append(current_install)
            continue
        if section == "install" and current_install is not None and indent >= 4:
            if line.startswith("- "):
                current_install["skills"].append(line[2:].strip())
    return data


def copy_file(src: Path, dest: Path, dry_run: bool, report: list[str]) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.is_file() and sha256(src) == sha256(dest):
        report.append(f"unchanged {dest}")
        return
    if dest.exists():
        backup = dest.with_name(dest.name + ".bak")
        report.append(f"backup {dest} -> {backup}")
        if not dry_run:
            shutil.copy2(dest, backup)
    report.append(f"write {dest}")
    if not dry_run:
        shutil.copy2(src, dest)


def copy_tree(src: Path, dest: Path, dry_run: bool, report: list[str]) -> None:
    for file in src.rglob("*"):
        if file.is_file():
            copy_file(file, dest / file.relative_to(src), dry_run, report)


def merge_hooks(src: Path, dest: Path, python_cmd: str, dry_run: bool, report: list[str]) -> None:
    incoming = json.loads(src.read_text(encoding="utf-8"))
    for items in incoming.get("hooks", {}).values():
        for item in items:
            item["command"] = item["command"].replace("python3", python_cmd)
    current = {"version": 1, "hooks": {}}
    if dest.exists():
        current = json.loads(dest.read_text(encoding="utf-8"))
        report.append(f"backup {dest} -> {dest}.bak")
        if not dry_run:
            shutil.copy2(dest, dest.with_name(dest.name + ".bak"))
    for event, items in incoming.get("hooks", {}).items():
        have = current.setdefault("hooks", {}).setdefault(event, [])
        for item in items:
            if item not in have:
                have.append(item)
    report.append(f"write {dest}")
    if not dry_run:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")


def skill_commands(lock: dict) -> list[list[str]]:
    cli = lock.get("skillsCli", "1.12.2")
    commands = []
    for entry in lock["install"]:
        source = lock["sources"][entry["source"]]
        repo = f"{source['repository']}@{source['commit']}"
        cmd = ["npx", "-y", f"skills@{cli}", "add", repo, "-g", "-a", "cursor", "-y"]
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
        if proc.returncode == 0 and "Python 3" in (proc.stdout + proc.stderr):
            return name
    raise SystemExit("Install Python 3 first.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install Harness Kit into a user account")
    parser.add_argument("--home", default=str(Path.home()), help="Target home directory")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-skills", action="store_true")
    args = parser.parse_args()

    home = Path(args.home).resolve()
    report: list[str] = []
    lock = parse_lock(ROOT / "integrations" / "skills" / "lock.yaml")
    python_cmd = find_python()

    if not args.skip_skills:
        if shutil.which("npx") is None:
            raise SystemExit("Install Node.js first.")
        for cmd in skill_commands(lock):
            report.append("run " + " ".join(cmd))
            if not args.dry_run:
                subprocess.run(cmd, check=True)

    skills_home = home / ".agents" / "skills"
    copy_tree(ROOT / "skills" / "deliver", skills_home / "deliver", args.dry_run, report)
    copy_tree(ROOT / "skills" / "new-project", skills_home / "new-project", args.dry_run, report)
    integrations_dest = skills_home / "deliver" / "integrations" / "skills"
    copy_tree(ROOT / "integrations" / "skills", integrations_dest, args.dry_run, report)

    agents_home = home / ".cursor" / "agents"
    for file in sorted((ROOT / "agents").glob("*.md")):
        copy_file(file, agents_home / file.name, args.dry_run, report)

    copy_file(ROOT / "hooks" / "guard.py", home / ".cursor" / "hooks" / "guard.py", args.dry_run, report)
    merge_hooks(ROOT / "hooks" / "hooks.json", home / ".cursor" / "hooks.json", python_cmd, args.dry_run, report)

    print("Harness Kit install" + (" (dry run)" if args.dry_run else ""))
    for line in report:
        print(line)
    print("Done. Restart the app, open a repo, and run /new-project.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
