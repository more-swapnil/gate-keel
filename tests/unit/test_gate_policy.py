import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import gate_policy  # noqa: E402


class GatePolicyTests(unittest.TestCase):
    def test_gate_table(self):
        self.assertEqual(gate_policy.required_gates("T0"), {"G1": False, "G2": False, "G3": True})
        self.assertEqual(gate_policy.required_gates("T1"), {"G1": True, "G2": False, "G3": True})
        self.assertEqual(gate_policy.required_gates("T2"), {"G1": True, "G2": True, "G3": True})

    def test_missing_approval_blocks_implementation_and_merge(self):
        decisions = {"G1": "missing", "G2": "missing", "G3": "missing"}
        self.assertFalse(gate_policy.may_start_implementation("T1", decisions))
        self.assertFalse(gate_policy.may_merge("T0", decisions, verification_passed=True))

    def test_rejection_blocks_progress(self):
        self.assertEqual(gate_policy.record_decision("reject"), "rejected")
        decisions = {"G1": "rejected", "G3": "approved"}
        self.assertFalse(gate_policy.may_start_implementation("T1", decisions))
        self.assertFalse(gate_policy.may_merge("T1", {"G1": "approved", "G3": "rejected"}, verification_passed=True))

    def test_approval_allows_t1_implementation_but_not_merge_without_g3(self):
        self.assertEqual(gate_policy.record_decision("G1 approved"), "approved")
        decisions = {"G1": "approved", "G3": "missing"}
        self.assertTrue(gate_policy.may_start_implementation("T1", decisions))
        self.assertFalse(gate_policy.may_merge("T1", decisions, verification_passed=True))

    def test_plan_change_invalidates_approval(self):
        self.assertTrue(gate_policy.plan_changed_after_approval("spec-v1", "spec-v2"))
        decisions = {"G1": "approved", "G2": "approved", "G3": "approved"}
        self.assertFalse(gate_policy.may_start_implementation("T2", decisions, plan_stale=True))
        self.assertFalse(gate_policy.may_merge("T2", decisions, verification_passed=True, plan_stale=True))

    def test_verification_failure_blocks_g3_merge(self):
        decisions = {"G1": "approved", "G3": "approved"}
        self.assertFalse(gate_policy.may_merge("T1", decisions, verification_passed=False))

    def test_t2_requires_g2(self):
        decisions = {"G1": "approved", "G2": "missing", "G3": "approved"}
        self.assertFalse(gate_policy.may_start_implementation("T2", decisions))
        self.assertFalse(gate_policy.may_merge("T2", decisions, verification_passed=True))

    def test_agent_cannot_treat_empty_reply_as_approval(self):
        self.assertEqual(gate_policy.record_decision(""), "missing")
        self.assertEqual(gate_policy.record_decision(None), "missing")


if __name__ == "__main__":
    unittest.main()
