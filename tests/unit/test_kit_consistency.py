import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class KitConsistencyTests(unittest.TestCase):
    def test_t0_path_does_not_require_tickets(self):
        deliver = read("skills/deliver/SKILL.md")
        implementer = read("agents/implementer.md")
        verifier = read("agents/verifier.md")
        self.assertIn("T0 does not need a spec or tickets", deliver)
        self.assertIn("Do not write a PRD, architecture note, or ticket set for T0", deliver)
        self.assertIn("T0: a brief path or brief text", implementer)
        self.assertIn("current working tree", implementer)
        self.assertIn("T0 brief", verifier)

    def test_gates_preserved(self):
        deliver = read("skills/deliver/SKILL.md")
        self.assertIn("G1 approves requirements and design", deliver)
        self.assertIn("G2 approves the high-risk implementation plan", deliver)
        self.assertIn("G3 approves final verified changes for merge", deliver)
        self.assertIn("Not required", deliver)
        self.assertIn("Never merge yourself", deliver)
        self.assertIn("No merge occurs without G3", deliver)
        self.assertIn("never approve its own work", deliver)

    def test_t0_worktree_is_conditional(self):
        deliver = read("skills/deliver/SKILL.md")
        self.assertIn("use the current working tree unless", deliver)
        self.assertIn("working tree unless the tree is dirty", deliver)
        self.assertNotIn("Create branch `feat/<slug>` using `using-git-worktrees` when the repo has commits", deliver)

    def test_one_primary_review(self):
        deliver = read("skills/deliver/SKILL.md")
        self.assertIn("Run **one** primary review: `ponytail-review`", deliver)
        self.assertIn("Do not also run a full `code-review` unless the human asks", deliver)

    def test_implement_skill_not_an_orchestrator(self):
        deliver = read("skills/deliver/SKILL.md")
        lock = read("integrations/skills/lock.yaml")
        self.assertIn("Do not also run Matt Pocock's `implement` skill", deliver)
        self.assertNotIn("- implement\n", lock)

    def test_capability_map_has_one_primary_per_activity(self):
        text = read("integrations/skills/capabilities.yaml")
        primaries = [line for line in text.splitlines() if line.strip().startswith("primary:")]
        self.assertGreaterEqual(len(primaries), 8)
        self.assertIn("primary: ponytail-review", text)
        self.assertIn("conflicts: [implement]", text)

    def test_lock_pins_are_full_shas(self):
        text = read("integrations/skills/lock.yaml")
        commits = [
            line.split(":", 1)[1].strip().strip('"')
            for line in text.splitlines()
            if line.strip().startswith("commit:")
        ]
        self.assertEqual(len(commits), 5)
        for commit in commits:
            self.assertRegex(commit, r"^[0-9a-f]{40}$")

    def test_new_project_records_finding_labels_and_baseline(self):
        text = read("skills/new-project/SKILL.md")
        self.assertIn("verified", text)
        self.assertIn("inferred", text)
        self.assertIn("unknown", text)
        self.assertIn("conflicting", text)
        self.assertIn("baseline.md", text)
        self.assertIn("Change no application code", text)

    def test_destructive_cleanup_rule_is_mandatory(self):
        agents = read("AGENTS.md")
        deliver = read("skills/deliver/SKILL.md")
        new_project = read("skills/new-project/SKILL.md")
        self.assertIn("No AI agent may execute recursive file deletion against an arbitrary user-supplied directory", agents)
        self.assertIn("registered sandbox manager", agents)
        self.assertIn("DENY", agents)
        self.assertIn("registered sandbox manager", deliver)
        self.assertIn("registered sandbox manager", new_project)
        self.assertTrue((ROOT / "docs" / "INCIDENT_2026-12-26.md").is_file())
        self.assertTrue((ROOT / "docs" / "INCIDENT_RESPONSE.md").is_file())
        self.assertTrue((ROOT / "docs" / "GITIGNORE_POLICY.md").is_file())
        self.assertTrue((ROOT / "CONTRIBUTING.md").is_file())
        self.assertTrue((ROOT / "SECURITY.md").is_file())
        self.assertTrue((ROOT / "VERSION").is_file())
        self.assertTrue((ROOT / "docs" / "SECURITY_STATUS.md").is_file())
        self.assertIn("Restricted", read("docs/SECURITY_STATUS.md"))
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), "1.0.0")
        readme = read("README.md")
        self.assertIn("npx gate-keel", readme)
        self.assertIn("unpublished", readme)
        self.assertIn("Gate-Keel", readme)
        self.assertTrue((ROOT / "product_identity.yaml").is_file())
        self.assertIn("publicName: Gate-Keel", read("product_identity.yaml"))
        self.assertIn("repositoryName: gate-keel", read("product_identity.yaml"))
        self.assertIn("1.0.0", read("product_identity.yaml"))
        self.assertIn("not required", read("docs/LICENSE_DECISION.md"))
        self.assertIn("Unreviewed", read("docs/SECURITY_STATUS.md"))
        self.assertFalse((ROOT / "LICENSE").exists())
        self.assertTrue((ROOT / "package.json").is_file())


if __name__ == "__main__":
    unittest.main()
