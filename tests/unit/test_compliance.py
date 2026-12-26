import copy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"

import sys

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from compliance_check import collect, validate  # noqa: E402


class ComplianceTests(unittest.TestCase):
    def setUp(self):
        self.data = collect(ROOT)

    def test_current_tree_passes_structural_checks(self):
        self.assertEqual(validate(self.data, release=False), [])

    def test_release_mode_reports_unresolved_rights(self):
        errors = validate(self.data, release=True)
        self.assertTrue(any("publicDistribution is blocked" in item for item in errors))
        self.assertFalse((ROOT / "LICENSE").exists())
        self.assertFalse(any("LICENSE is withheld" in item for item in errors))

    def test_unknown_license_is_reported(self):
        data = copy.deepcopy(self.data)
        data["sources"][0]["license"] = "unknown"
        self.assertTrue(any(item.startswith("unknown license:") for item in validate(data)))

    def test_missing_source_url_is_reported(self):
        data = copy.deepcopy(self.data)
        data["sources"][0]["sourceUrl"] = ""
        self.assertTrue(any(item.startswith("missing source URL:") for item in validate(data)))

    def test_missing_commit_is_reported(self):
        data = copy.deepcopy(self.data)
        data["lock"]["sources"]["mattpocock"]["commit"] = ""
        self.assertTrue(any(item.startswith("missing commit:") for item in validate(data)))

    def test_missing_attribution_is_reported(self):
        data = copy.deepcopy(self.data)
        data["notices"] = data["notices"].replace("tdd", "missing-skill-name")
        self.assertTrue(any(item == "missing attribution: tdd" for item in validate(data)))

    def test_cc_by_sa_classification_is_required(self):
        data = copy.deepcopy(self.data)
        for item in data["sources"]:
            if item["id"] == "trailofbits":
                item["license"] = "MIT"
        self.assertIn("CC BY-SA classification missing for trailofbits", validate(data))

    def test_restricted_source_in_default_installation_is_reported(self):
        data = copy.deepcopy(self.data)
        data["lock"]["install"][0]["skills"].append("diagnosing-bugs")
        errors = validate(data)
        self.assertTrue(any("restricted source in default installation: diagnosing-bugs" in item for item in errors))

    def test_duplicate_attribution_is_reported(self):
        data = copy.deepcopy(self.data)
        data["notices"] += "\n### Matt Pocock skills\n"
        self.assertIn("duplicate attribution", validate(data))

    def test_original_versus_third_party_ownership(self):
        data = copy.deepcopy(self.data)
        data["coc"] = "SPDX-License-Identifier: Apache-2.0\n" + data["coc"]
        errors = validate(data)
        self.assertTrue(any("third-party content" in item for item in errors))

    def test_changed_upstream_content_is_reported(self):
        data = copy.deepcopy(self.data)
        data["skill_dirs"] = data["skill_dirs"] + ["tdd"]
        self.assertTrue(any(item.startswith("changed upstream content") for item in validate(data)))

    def test_missing_notice_obligation_is_reported_when_notice_appears_without_need(self):
        data = copy.deepcopy(self.data)
        data["notice_exists"] = True
        self.assertIn("NOTICE exists without an identified Apache NOTICE obligation", validate(data))


if __name__ == "__main__":
    unittest.main()
