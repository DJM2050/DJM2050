import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from intent_validator import validate


class IntentTests(unittest.TestCase):
    def sample(self):
        return {"segments":[{"id":"a"},{"id":"b"}],"endpoints":[{"id":"e","segment":"a"}],
                "policies":[{"id":"p","source":"a","destination":"b","action":"allow"}],
                "required_flows":[{"source":"a","destination":"b"}]}

    def test_valid_intent_passes(self):
        self.assertEqual(validate(self.sample())["status"],"PASS")

    def test_unknown_endpoint_segment_fails(self):
        d=self.sample(); d["endpoints"][0]["segment"]="x"
        self.assertEqual(validate(d)["status"],"FAIL")

    def test_unknown_policy_segment_fails(self):
        d=self.sample(); d["policies"][0]["destination"]="x"
        self.assertEqual(validate(d)["status"],"FAIL")

    def test_undeclared_flow_warns(self):
        d=self.sample(); d["required_flows"].append({"source":"b","destination":"a"})
        self.assertEqual(validate(d)["status"],"WARNING")

    def test_denied_required_flow_warns(self):
        d=self.sample(); d["policies"][0]["action"]="deny"
        self.assertEqual(validate(d)["status"],"WARNING")

    def test_duplicate_segment_fails(self):
        d=self.sample(); d["segments"].append({"id":"a"})
        self.assertEqual(validate(d)["status"],"FAIL")


if __name__=="__main__": unittest.main()
