import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from drift import assess
B={"baseline":{"ssh":"off","audit":"on"},"observed":{"ssh":"off","audit":"on"}}
class DriftTests(unittest.TestCase):
 def test_clean_baseline(self): self.assertTrue(assess(B)["compliant"])
 def test_detect_changed_value(self):
  d={**B,"observed":{"ssh":"on","audit":"on"}}; self.assertEqual(assess(d)["findings"][0]["status"],"DRIFT")
 def test_detect_missing_key(self):
  d={**B,"observed":{"ssh":"off"}}; self.assertEqual(assess(d)["findings"][0]["status"],"MISSING")
 def test_detect_unbaselined_key(self):
  d={**B,"observed":{"ssh":"off","audit":"on","telnet":"on"}}; self.assertIn("UNBASELINED",[x["status"] for x in assess(d)["findings"]])
 def test_empty_configuration(self): self.assertTrue(assess({"baseline":{},"observed":{}})["compliant"])
 def test_multiple_findings(self):
  d={"baseline":{"a":1,"b":2},"observed":{"a":9,"c":3}}; self.assertEqual(len(assess(d)["findings"]),3)
if __name__=="__main__": unittest.main()
