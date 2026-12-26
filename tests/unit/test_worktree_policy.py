import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import worktree_policy  # noqa: E402


class WorktreePolicyTests(unittest.TestCase):
    def test_t0_clean_tree_uses_direct_working_tree(self):
        decision = worktree_policy.decide_worktree("T0")
        self.assertFalse(decision.use_worktree)

    def test_t0_dirty_tree_uses_worktree(self):
        decision = worktree_policy.decide_worktree("T0", dirty=True)
        self.assertTrue(decision.use_worktree)
        self.assertIn("dirty", decision.reason)

    def test_t0_concurrent_agent_uses_worktree(self):
        self.assertTrue(worktree_policy.decide_worktree("T0", concurrent_agent=True).use_worktree)

    def test_t0_shared_or_risky_uses_worktree(self):
        self.assertTrue(worktree_policy.decide_worktree("T0", shared_or_risky=True).use_worktree)

    def test_t0_isolation_needed_uses_worktree(self):
        self.assertTrue(worktree_policy.decide_worktree("T0", isolation_needed=True).use_worktree)

    def test_t1_recommends_worktree(self):
        self.assertTrue(worktree_policy.decide_worktree("T1").use_worktree)

    def test_t2_requires_worktree_when_practical(self):
        self.assertTrue(worktree_policy.decide_worktree("T2").use_worktree)

    def test_dirty_tree_without_practical_worktree_stops(self):
        decision = worktree_policy.decide_worktree("T0", dirty=True, worktree_practical=False)
        self.assertFalse(decision.use_worktree)
        self.assertIn("stop and ask", decision.reason)


if __name__ == "__main__":
    unittest.main()
