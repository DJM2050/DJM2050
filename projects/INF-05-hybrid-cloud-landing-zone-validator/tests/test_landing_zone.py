import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from landing_zone import validate


class LandingZoneTests(unittest.TestCase):
    def valid(self):
        return {"provider":"cloud","account_name":"acct","environment":"production","owner":"team","region":"r1",
                "central_identity":True,"mfa_required":True,"audit_logging":True,"network_segmentation":True,
                "encryption_at_rest":True,"backup_policy":True,"budget_owner":True,"mandatory_tags":["owner"]}

    def test_valid_configuration_passes(self):
        self.assertEqual(validate(self.valid())["status"], "PASS")

    def test_disabled_control_is_gap(self):
        data = self.valid()
        data["mfa_required"] = False
        self.assertEqual(validate(data)["status"], "GAP")

    def test_missing_owner_is_error(self):
        data = self.valid()
        data["owner"] = ""
        self.assertEqual(validate(data)["status"], "FAIL")

    def test_invalid_environment_is_error(self):
        data = self.valid()
        data["environment"] = "production-like"
        self.assertEqual(validate(data)["status"], "FAIL")

    def test_non_boolean_control_is_error(self):
        data = self.valid()
        data["audit_logging"] = "yes"
        self.assertEqual(validate(data)["status"], "FAIL")

    def test_invalid_tags_are_error(self):
        data = self.valid()
        data["mandatory_tags"] = ["owner", ""]
        self.assertEqual(validate(data)["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
