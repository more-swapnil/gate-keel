#!/usr/bin/env python3
"""Cursor / Grok Build hook. A guardrail against mistakes, NOT a security boundary."""
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys

SECRET_FILE = re.compile(
    r"(^|[/\\])(\.env(?!\.(example|sample|template)$)(\.[\w-]+)?|id_rsa|id_ed25519|[^/\\]+\.pem)$",
    re.I,
)
DB_CLIENT = re.compile(
    r"\b(psql|mysql|sqlite3|sqlcmd|mongosh|prisma|alembic|knex|rails)\b",
    re.I,
)
READERS = re.compile(
    r"\b(cat|type|get-content|gc|less|more|head|tail|bat|nl)\b",
    re.I,
)
SEARCHERS = re.compile(r"\b(grep|rg|findstr|select-string)\b", re.I)


def _result(permission: str, message: str = "") -> tuple[str, str]:
    return permission, message


def _strictest(current: tuple[str, str], candidate: tuple[str, str]) -> tuple[str, str]:
    rank = {"allow": 0, "ask": 1, "deny": 2}
    return candidate if rank[candidate[0]] > rank[current[0]] else current


def _split_commands(command: str) -> list[str]:
    parts = re.split(r"\s*(?:&&|\|\||;)\s*", command)
    return [part.strip() for part in parts if part.strip()]


def _unquote(command: str) -> str:
    return re.sub(r"[\"']([^\"']*)[\"']", r"\1", command)


def _tokens(command: str) -> list[str]:
    try:
        return shlex.split(command, posix=True)
    except ValueError:
        return command.split()


def _is_secret_path(path: str) -> bool:
    normalized = path.replace("\\", "/").strip().strip("\"'")
    name = normalized.rsplit("/", 1)[-1]
    if name in {".env.example", ".env.sample", ".env.template"}:
        return False
    return bool(SECRET_FILE.search(normalized) or SECRET_FILE.search(name))


def _strip_commit_message(command: str) -> str:
    return re.sub(
        r"(\bgit\b.*\bcommit\b.*?(?:-m|--message)\s+)(\"[^\"]*\"|'[^']*'|\S+)",
        r"\1MSG",
        command,
        flags=re.I,
    )


def _looks_like_sandbox_cleanup(command: str) -> bool:
    text = _unquote(command)
    return bool(
        re.search(r"sandbox_manager\.py\b", text, re.I)
        and re.search(r"\bcleanup\b", text, re.I)
        and re.search(r"--id\b", text, re.I)
        and not re.search(r"--path\b", text, re.I)
    )


def _recursive_delete_present(command: str) -> bool:
    text = _unquote(command)
    patterns = (
        r"\brm\b[^\n]*\s(-[a-zA-Z]*r[a-zA-Z]*|--recursive)\b",
        r"\bremove-item\b[^\n]*-recurse\b",
        r"\bri\b[^\n]*-recurse\b",
        r"\b(rd|rmdir|del|erase)\b[^\n]*/s\b",
        r"\bshutil\.rmtree\b",
    )
    return any(re.search(pattern, text, re.I) for pattern in patterns)


def _dangerous_delete_target(command: str) -> bool:
    text = _unquote(command)
    return bool(
        re.search(
            r"(^|[\s\"'=])(/|/\*|~|~/|\$HOME|\$home|\$\{HOME\}|\$PROFILE|\$\{PROFILE\}|%USERPROFILE%|%HOMEPATH%|\.git)([\\/\s\"']|$)",
            text,
            re.I,
        )
        or re.search(r"[A-Za-z]:[\\/]?(\s|$|\"|')", text)
    )


def _rm_decision(command: str) -> tuple[str, str] | None:
    if _looks_like_sandbox_cleanup(command):
        return None
    if _recursive_delete_present(command):
        if _dangerous_delete_target(command) or re.search(r"\$home\b|\$HOME\b|\$PROFILE\b", command, re.I):
            return _result("deny", "Recursive deletion of a root, home, profile, or .git path is blocked.")
        return _result(
            "deny",
            "Recursive deletion is blocked unless it is a registered sandbox_manager cleanup --id command. Pattern checks cannot fully parse every shell.",
        )
    tokens = _tokens(_unquote(command))
    if not tokens or tokens[0].lower() not in {"rm", "del", "remove-item"}:
        if not re.search(r"\brm\b|\bremove-item\b", command, re.I):
            return None
        tokens = _tokens(_unquote(command))
        try:
            index = next(i for i, token in enumerate(tokens) if token.lower() in {"rm", "remove-item"})
        except StopIteration:
            return None
        tokens = tokens[index:]
    flags = "".join(token[1:] for token in tokens[1:] if token.startswith("-") and not token.startswith("--"))
    long_flags = {token.lower() for token in tokens[1:] if token.startswith("--")}
    recursive = "r" in flags.lower() or "--recursive" in long_flags or "-recurse" in {t.lower() for t in tokens}
    force = "f" in flags.lower() or "--force" in long_flags or "-force" in {t.lower() for t in tokens}
    targets = [token for token in tokens[1:] if not token.startswith("-")]
    dangerous = {"/", "/*", "~", "~/", "$HOME", "$HOME/", "$home", ".git", ".git/"}
    if recursive and (force or tokens[0].lower() == "remove-item"):
        for target in targets:
            cleaned = target.rstrip("/\\")
            if target in dangerous or cleaned in {".git", "/", "~", "$HOME", "$home"} or cleaned.endswith("/.git"):
                return _result("deny", "Deleting a root, home, or .git path is blocked.")
    return None


def _git_decision(command: str, cwd: str | None, original: str) -> tuple[str, str] | None:
    text = _unquote(command)
    if not re.search(r"\bgit\b", text, re.I):
        return None
    if re.search(r"\bgit\b.*\bpush\b.*(--force\b|--force-with-lease\b|--mirror\b|\s-f\b|\s\+\S+)", text, re.I):
        return _result("deny", "Force push is blocked.")
    if re.search(r"\bgit\b.*\bpush\b.*\s--all\b", text, re.I):
        return _result("deny", "Pushing every branch is blocked.")
    if re.search(r"\bgit\b.*\bpush\b.*(?:^|[\s:/])(main|master)(?:\s|$)", text, re.I):
        return _result("deny", "Push a feature branch and open a PR.")
    if re.search(r"\bgit\b.*\breset\b.*--hard\b", text, re.I):
        return _result("ask", "Hard reset discards local work. Confirm this is intended.")
    if re.search(r"\bgit\b.*\bclean\b.*-[a-z]*f", text, re.I):
        return _result("ask", "git clean deletes untracked files. Confirm this is intended.")
    if re.search(r"\bgit\b.*\bpush\b", text, re.I):
        if re.search(r"\bgit\b.*\bcheckout\b.*\b(main|master)\b", _unquote(original), re.I):
            return _result("deny", "Push a feature branch and open a PR.")
        if re.search(r"(^|[\s;&|])(cd|chdir|set-location)\b", original, re.I) or re.search(r"\bgit\s+-C\b", original, re.I):
            if not re.search(r"\bgit\b.*\bpush\b.+\s+\S+\s+\S+", text, re.I):
                return _result("ask", "Cannot verify the branch after changing directory.")
        try:
            branch = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=cwd or None,
                capture_output=True,
                text=True,
                timeout=5,
            ).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            branch = ""
        if branch in {"main", "master"}:
            return _result("deny", "You are on the main branch. Push a feature branch.")
    return None


def _sql_decision(command: str) -> tuple[str, str] | None:
    if SEARCHERS.search(command) and not DB_CLIENT.search(command):
        return None
    inspected = command if DB_CLIENT.search(command) else _strip_commit_message(command)
    if not DB_CLIENT.search(command):
        inspected = _unquote(_strip_commit_message(command))
        if re.search(r"\bgit\b.*\bcommit\b", command, re.I):
            return None
    if re.search(r"\b(drop\s+(database|schema|table)|truncate\s+table)\b", inspected, re.I):
        return _result("deny", "Destructive SQL is blocked.")
    if re.search(r"\bdelete\s+from\b", inspected, re.I):
        return _result("ask", "DELETE can remove data. Confirm the target is not production.")
    return None


def _secret_command_decision(command: str) -> tuple[str, str] | None:
    if re.search(r"\bgit\b.*\bcommit\b", command, re.I):
        return None
    if SEARCHERS.search(command) and not READERS.search(command):
        return None
    tokens = _tokens(command)
    if READERS.search(command) or re.search(r"\b(cp|copy|mv|move)\b", command, re.I):
        for token in tokens[1:]:
            if _is_secret_path(token):
                return _result("deny", "Command touches a secret file.")
    if re.search(r"(^|[\s\"'=])(\.env(?!\.(example|sample|template)\b)(\.[\w-]+)?|id_rsa|id_ed25519)\b", command):
        if READERS.search(command):
            return _result("deny", "Command touches a secret file.")
    return None


def decide_command(command: str, cwd: str | None = None) -> tuple[str, str]:
    decision = _result("allow")
    if not command.strip():
        return decision

    if re.search(r"\b(printenv|env)\b\s*$", command.strip(), re.I) or command.strip().lower() in {"printenv", "env"}:
        decision = _strictest(decision, _result("ask", "Dumping the environment can expose secrets."))
    if re.search(r"\b(base64\s+-d|base64\s+--decode)\b.*\|\s*(bash|sh|zsh|pwsh|powershell)\b", command, re.I):
        decision = _strictest(decision, _result("ask", "Decoded content piped to a shell needs confirmation."))
    if re.search(r"\b(curl|wget)\b.+\|\s*(bash|sh|zsh)\b", command, re.I):
        decision = _strictest(decision, _result("ask", "Piping a download to a shell needs confirmation."))

    for part in _split_commands(command) or [command]:
        rm_decision = _rm_decision(part)
        if rm_decision:
            decision = _strictest(decision, rm_decision)
        git_decision = _git_decision(part, cwd, command)
        if git_decision:
            decision = _strictest(decision, git_decision)
        sql_decision = _sql_decision(part)
        if sql_decision:
            decision = _strictest(decision, sql_decision)
        secret_decision = _secret_command_decision(part)
        if secret_decision:
            decision = _strictest(decision, secret_decision)
        if re.search(r"\bgh\s+pr\s+merge\b", part, re.I) or re.search(r"\bgh\s+api\b.*\/merge\b", part, re.I):
            decision = _strictest(decision, _result("deny", "Only the human merges."))
        if re.search(
            r"\b(terraform\s+(apply|destroy)|kubectl\s+(apply|delete)|helm\s+upgrade|docker\s+push|vercel\b.*--prod|npm\s+publish|(prisma|alembic|knex|rails)\b.*\b(migrate|upgrade))\b",
            part,
            re.I,
        ):
            decision = _strictest(decision, _result("ask", "Deploy, publish or migration: confirm the target is not production."))
        if re.search(r"\b(sed|perl)\b.*\bhooks[/\\]guard\.py\b|\brm\b.*\bhooks(\.json|[/\\]guard\.py)\b", part, re.I):
            decision = _strictest(decision, _result("deny", "The safety hook files are protected."))
    return decision


def decide(data: dict) -> tuple[str, str]:
    path = data.get("file_path")
    if path is not None:
        if _is_secret_path(str(path)):
            return _result("deny", "Secret files are not readable by agents.")
        return _result("allow")
    return decide_command(str(data.get("command", "")), data.get("cwd"))


if __name__ == "__main__":
    permission, why = decide(json.load(sys.stdin))
    print(json.dumps({"permission": permission, "user_message": why, "agent_message": why}))
