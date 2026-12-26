import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def lock_skills(section):
    text = read("integrations/skills/lock.yaml")
    skills = []
    current = None
    for line in text.splitlines():
        if line.startswith("install:"):
            current = "install"
            continue
        if line.startswith("restricted:"):
            current = "restricted"
            continue
        if current == section and line.startswith("      - "):
            skills.append(line.split("- ", 1)[1].strip())
    return skills


def capability_status():
    text = read("integrations/skills/capabilities.yaml")
    status = {}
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


class GovernanceTests(unittest.TestCase):
    def test_public_name_is_approved_and_central(self):
        text = read("product_identity.yaml")
        self.assertIn("publicName: Gate-Keel", text)
        self.assertIn("repositoryName: gate-keel", text)
        self.assertIn("repositoryUrl: https://github.com/more-swapnil/gate-keel", text)
        self.assertIn("npmPackageName: gate-keel", text)
        self.assertIn("cliName: gate-keel", text)
        self.assertIn("localRepositoryName: gate-keel", text)
        self.assertIn("retiredPublicName: Harness Kit", text)
        self.assertIn("publicIdentityStatus: approved", text)
        self.assertIn("copyrightHolder: Swapnil More", text)
        self.assertIn("type: none", text)
        self.assertIn("status: not-required", text)
        self.assertIn("version: 1.0.0", text)

    def test_license_decision_records_apache_without_relicensing_skills(self):
        text = read("docs/LICENSE_DECISION.md")
        self.assertIn("not required", text)
        self.assertIn("CC BY-SA 4.0", text)
        self.assertIn("Copyright (c) 2026 Matt Pocock", text)
        self.assertIn("Copyright (c) 2025 Jesse Vincent", text)
        self.assertIn("Copyright (c) 2026 DietrichGebert", text)
        self.assertIn("Copyright (c) 2026 Ayoub Ghriss", text)
        self.assertIn("Swapnil More", text)
        self.assertFalse((ROOT / "LICENSE").exists())

    def test_only_approved_skills_are_in_default_install(self):
        status = capability_status()
        installed = lock_skills("install")
        restricted = lock_skills("restricted")
        self.assertEqual(installed, ["tdd", "verification-before-completion", "ponytail"])
        for skill in installed:
            self.assertEqual(status[skill], "Approved", skill)
        for skill in restricted:
            self.assertEqual(status[skill], "Restricted", skill)
        self.assertNotIn("using-git-worktrees", installed)
        self.assertNotIn("diagnosing-bugs", installed)
        register = read("docs/SECURITY_STATUS.md")
        self.assertIn("Unreviewed", register)
        self.assertIn("Rejected", register)
        self.assertIn("Snyk Pass", register)
        for skill, value in status.items():
            self.assertIn(skill, register)
            self.assertIn(value, register)

    def test_version_source_is_consistent(self):
        version = read("VERSION").strip()
        self.assertEqual(version, "1.0.0")
        self.assertIn(version, read("README.md"))
        self.assertIn(version, read("CHANGELOG.md"))
        self.assertIn(version, read("product_identity.yaml"))
        self.assertIn("unpublished", read("CHANGELOG.md"))


if __name__ == "__main__":
    unittest.main()
