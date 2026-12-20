import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from governance import assess
BASE={"id":"p1","name":"Refresh","owner":"Infra","classification":"CAPEX","currency":"ETB","amount":100,"lifecycle_risk":"medium","reviews":{"business_owner":"approved","architecture":"approved","security":"approved","operations":"approved"},"approval_status":"approved"}
class GovernanceTests(unittest.TestCase):
 def test_fully_approved_ready(self): self.assertEqual(assess({"proposals":[BASE]})["results"][0]["decision"],"READY")
 def test_missing_owner_hold(self):
  d={**BASE,"owner":""}; self.assertEqual(assess({"proposals":[d]})["results"][0]["decision"],"HOLD")
 def test_review_gate_hold(self):
  d={**BASE,"reviews":{**BASE["reviews"],"security":"pending"}}; self.assertEqual(assess({"proposals":[d]})["results"][0]["decision"],"HOLD")
 def test_unapproved_investment_hold(self):
  d={**BASE,"approval_status":"pending"}; self.assertEqual(assess({"proposals":[d]})["results"][0]["decision"],"HOLD")
 def test_invalid_financial_classification(self):
  d={**BASE,"classification":"MIXED"}; self.assertEqual(assess({"proposals":[d]})["results"][0]["decision"],"HOLD")
 def test_negative_amount_hold(self):
  d={**BASE,"amount":-1}; self.assertEqual(assess({"proposals":[d]})["results"][0]["decision"],"HOLD")
if __name__=="__main__": unittest.main()
