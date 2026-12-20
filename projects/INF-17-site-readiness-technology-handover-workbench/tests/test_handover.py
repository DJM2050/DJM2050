import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from handover import assess
BASE={"readiness_gates":[{"name":"power","status":"passed"}],"boq":[{"id":"b1","quantity":1}],"installed_assets":[{"id":"a1","boq_id":"b1","quantity":1}]}
class HandoverTests(unittest.TestCase):
 def test_ready_site(self): self.assertTrue(assess(BASE)["readiness_passed"])
 def test_pending_gate_blocks(self):
  d={**BASE,"readiness_gates":[{"name":"power","status":"pending"}]}; self.assertFalse(assess(d)["readiness_passed"])
 def test_waiver_requires_reference(self):
  d={**BASE,"readiness_gates":[{"name":"safety","status":"waived"}]}; self.assertFalse(assess(d)["valid"])
 def test_quantity_variance(self):
  d={**BASE,"installed_assets":[{"id":"a1","boq_id":"b1","quantity":2}]}; self.assertEqual(assess(d)["variances"][0]["status"],"QUANTITY_VARIANCE")
 def test_unmatched_asset(self):
  d={**BASE,"installed_assets":[{"id":"a1","boq_id":"missing","quantity":1}]}; self.assertEqual(assess(d)["unmatched_installed_assets"],["a1"])
 def test_duplicate_boq_id(self):
  d={**BASE,"boq":BASE["boq"]*2}; self.assertFalse(assess(d)["valid"])
if __name__=="__main__": unittest.main()
