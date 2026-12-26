#!/usr/bin/env python3
"""Lightweight license, attribution, and provenance checks for Gate-Keel."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from harness_install import parse_lock  # noqa: E402

KNOWN_LICENSES = {"MIT", "CC-BY-SA-4.0", "CC-BY-4.0"}
KIT_SKILL_DIRS = {"deliver", "new-project"}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
APACHE_MARKERS = ("SPDX-License-Identifier: Apache-2.0", "Apache License, Version 2.0")


def read(root: Path, rel: str) -> str:
    return (root / rel).read_text(encoding="utf-8")


def parse_sources(text: str) -> list[dict]:
    sources: list[dict] = []
    current: dict | None = None
    in_selected = False
    for raw in text.splitlines():
        if raw.startswith("sources:"):
            continue
        if raw.startswith("  - id:"):
            current = {
                "id": raw.split(":", 1)[1].strip(),
                "sourceUrl": "",
                "license": "",
                "skills": [],
            }
            sources.append(current)
            in_selected = False
            continue
        if current is None:
            continue
        stripped = raw.strip()
        if stripped.startswith("sourceUrl:"):
            current["sourceUrl"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("license:"):
            current["license"] = stripped.split(":", 1)[1].strip()
        elif stripped == "selectedSkills:":
            in_selected = True
        elif stripped.startswith("notSelected:") or stripped.startswith("dependencies:") or stripped.startswith("conflicts:") or stripped.startswith("notes:"):
            in_selected = False
        elif in_selected and stripped.startswith("- name:"):
            current["skills"].append(stripped.split(":", 1)[1].strip())
    return sources


def parse_skill_security(text: str) -> dict[str, str]:
    status: dict[str, str] = {}
    in_map = False
    for line in text.splitlines():
        if line.startswith("skillSecurity:"):
            in_map = True
            continue
        if in_map:
            if not line.startswith("  ") or line.startswith("defaults:"):
                break
            if ":" in line:
                name, value = line.strip().split(":", 1)
                status[name] = value.strip()
    return status


def parse_compliance(text: str) -> dict[str, str]:
    status: dict[str, str] = {}
    current = None
    in_compliance = False
    for raw in text.splitlines():
        if raw.startswith("compliance:"):
            in_compliance = True
            continue
        if not in_compliance:
            continue
        if raw.startswith("  ") and raw.strip().endswith(":") and not raw.startswith("    "):
            current = raw.strip()[:-1]
            continue
        if current and raw.strip().startswith("status:"):
            status[current] = raw.split(":", 1)[1].strip()
        elif current and raw.strip().startswith("selected:"):
            status[current + ".selected"] = raw.split(":", 1)[1].strip()
    return status


def lock_skill_names(lock: dict, section: str) -> list[str]:
    return [skill for entry in lock.get(section) or [] for skill in entry.get("skills") or []]


def apache_header_present(text: str) -> bool:
    head = "\n".join(text.splitlines()[:20])
    return any(marker in head for marker in APACHE_MARKERS)


def collect(root: Path) -> dict:
    lock = parse_lock(root / "integrations" / "skills" / "lock.yaml")
    sources = parse_sources(read(root, "integrations/skills/sources.yaml"))
    return {
        "root": root,
        "lock": lock,
        "sources": sources,
        "security": parse_skill_security(read(root, "integrations/skills/capabilities.yaml")),
        "compliance": parse_compliance(read(root, "compliance.yaml")),
        "notices": read(root, "THIRD_PARTY_NOTICES.md"),
        "provenance": read(root, "docs/COPYRIGHT_PROVENANCE.md"),
        "coc": read(root, "CODE_OF_CONDUCT.md"),
        "dco": read(root, "DCO"),
        "identity": read(root, "product_identity.yaml"),
        "license_exists": (root / "LICENSE").exists(),
        "notice_exists": (root / "NOTICE").exists(),
        "skill_dirs": sorted(p.name for p in (root / "skills").iterdir() if p.is_dir()),
        "cc_license_exists": (root / "THIRD_PARTY_LICENSES" / "CC-BY-4.0.txt").exists(),
    }


def validate(data: dict, release: bool = False) -> list[str]:
    errors: list[str] = []
    lock = data["lock"]
    sources = data["sources"]
    security = data["security"]
    notices = data["notices"]
    provenance = data["provenance"]
    compliance = data["compliance"]

    source_ids = {item["id"] for item in sources}
    lock_ids = set((lock.get("sources") or {}).keys())
    if source_ids != lock_ids:
        errors.append("source registry and lockfile source ids differ")

    selected = []
    for item in sources:
        selected.extend(item["skills"])
        if not item.get("sourceUrl"):
            errors.append(f"missing source URL: {item['id']}")
        license_id = item.get("license") or ""
        if not license_id or license_id.lower() in {"unknown", "unlicensed", "none"}:
            errors.append(f"unknown license: {item['id']}")
        elif license_id not in KNOWN_LICENSES:
            errors.append(f"unrecognized license identifier: {item['id']}={license_id}")
        if item["id"] not in notices:
            errors.append(f"missing attribution: {item['id']}")
        commit = ((lock.get("sources") or {}).get(item["id"]) or {}).get("commit", "")
        if not SHA_RE.match(commit or ""):
            errors.append(f"missing commit: {item['id']}")
        elif commit not in notices:
            errors.append(f"missing attribution commit: {item['id']}")
        if item.get("license") and item["license"] not in notices and item["license"].replace("-", " ") not in notices:
            # CC-BY-SA-4.0 is written as CC BY-SA 4.0 in notices.
            pretty = item["license"].replace("CC-BY-SA-4.0", "CC BY-SA 4.0").replace("CC-BY-4.0", "CC BY 4.0")
            if pretty not in notices:
                errors.append(f"missing license attribution: {item['id']}")

    locked_skills = set(lock_skill_names(lock, "install") + lock_skill_names(lock, "restricted"))
    for skill in selected:
        if skill not in locked_skills:
            errors.append(f"external skill has no lock entry: {skill}")
        if skill not in notices:
            errors.append(f"missing attribution: {skill}")

    default_skills = lock_skill_names(lock, "install")
    for skill in default_skills:
        state = security.get(skill)
        if state in {"Restricted", "Unreviewed", "Rejected"}:
            errors.append(f"restricted source in default installation: {skill}")
        if state != "Approved":
            errors.append(f"default install skill is not Approved: {skill}")

    trail = next((item for item in sources if item["id"] == "trailofbits"), None)
    if trail is None:
        errors.append("missing trailofbits source")
    else:
        if trail.get("license") != "CC-BY-SA-4.0":
            errors.append("CC BY-SA classification missing for trailofbits")
        if "CC BY-SA 4.0" not in notices:
            errors.append("CC BY-SA classification missing from notices")
        if re.search(r"License:\s*MIT[^\n]*Trail of Bits|Trail of Bits[^\n]*License:\s*MIT", notices):
            errors.append("Trail of Bits content described as MIT")
        if "License: CC BY-SA 4.0" not in notices:
            errors.append("CC BY-SA classification missing from notices")
        if "differential-review" not in provenance or "CC-BY-SA-4.0" not in provenance:
            errors.append("CC BY-SA classification missing from provenance")

    heading_ids = re.findall(r"^### (.+)$", notices, flags=re.M)
    if len(heading_ids) != len(set(heading_ids)):
        errors.append("duplicate attribution")

    if apache_header_present(data["coc"]):
        errors.append("original Apache header added to third-party content: CODE_OF_CONDUCT.md")
    if "Apache-2.0" in data["coc"] or "Copyright 2026 Swapnil More" in data["coc"]:
        errors.append("third-party Code of Conduct claimed as original Apache-2.0 work")
    if "Contributor Covenant" not in data["coc"] or "creativecommons.org/licenses/by/4.0" not in data["coc"]:
        errors.append("required upstream notices missing from CODE_OF_CONDUCT.md")
    if "Copyright (C) 2004, 2006 The Linux Foundation and its contributors." not in data["dco"]:
        errors.append("required upstream notices missing from DCO")

    extra_skill_dirs = [name for name in data["skill_dirs"] if name not in KIT_SKILL_DIRS]
    if extra_skill_dirs:
        errors.append("changed upstream content vendored into skills/: " + ", ".join(extra_skill_dirs))

    if "GK-UNK-001" not in provenance:
        errors.append("unresolved provenance is not recorded")
    if "not Swapnil More" not in provenance and "not Swapnil More" not in notices:
        errors.append("original versus third-party ownership is not distinguished")

    required_notices = [
        "Copyright (c) 2026 Matt Pocock",
        "Copyright (c) 2025 Jesse Vincent",
        "Copyright (c) 2026 DietrichGebert",
        "Copyright (c) 2026 Ayoub Ghriss",
        "Trail of Bits",
    ]
    for notice in required_notices:
        if notice not in notices:
            errors.append(f"required upstream notices missing: {notice}")

    if data["notice_exists"]:
        errors.append("NOTICE exists without an identified Apache NOTICE obligation")

    if not data["cc_license_exists"]:
        errors.append("missing licenses: THIRD_PARTY_LICENSES/CC-BY-4.0.txt")

    pending_keys = [
        "originalCopyright",
        "license",
        "thirdPartyAttribution",
        "contributorRights",
        "employmentIpReview",
        "trademarkScreening",
    ]
    blockers = []
    for key in pending_keys:
        allowed = {"confirmed"}
        if key == "license":
            allowed.add("not-required")
        if compliance.get(key) not in allowed:
            blockers.append(f"unresolved provenance or rights: {key}={compliance.get(key)}")
    if compliance.get("publicDistribution") != "allowed":
        blockers.append("publicDistribution is blocked")
    license_not_required = "status: not-required" in data["identity"]
    if data["license_exists"] and license_not_required:
        errors.append("LICENSE exists after the maintainer said a project copyright LICENSE is not required")
    if not license_not_required and not data["license_exists"]:
        blockers.append("LICENSE is withheld pending rights confirmation")
    if not license_not_required and "approved-pending-rights-confirmation" not in data["identity"] and not data["license_exists"]:
        errors.append("license status is inconsistent with missing LICENSE")

    if release:
        errors.extend(blockers)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check Gate-Keel license and attribution consistency.")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--release", action="store_true", help="Fail if public distribution is still blocked.")
    args = parser.parse_args(argv)
    root = Path(args.root)
    errors = validate(collect(root), release=args.release)
    if errors:
        for item in errors:
            print(item)
        return 1
    print("compliance check passed")
    if not args.release:
        print("public distribution remains blocked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
