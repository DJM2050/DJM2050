import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analytics import analyze
S={"service_id":"s","window_minutes":1000,"downtime_minutes":1,"availability_target_pct":99.8,"capacity":{"cpu":{"capacity":100,"used":70}}}
class AnalyticsTests(unittest.TestCase):
 def test_availability(self): self.assertEqual(analyze({"services":[S]})["services"][0]["availability_pct"],99.9)
 def test_sla_met(self): self.assertTrue(analyze({"services":[S]})["services"][0]["sla_met"])
 def test_sla_missed(self):
  d={**S,"downtime_minutes":5}; self.assertFalse(analyze({"services":[d]})["services"][0]["sla_met"])
 def test_capacity_headroom(self): self.assertEqual(analyze({"services":[S]})["services"][0]["capacity"]["cpu"]["headroom_pct"],30)
 def test_invalid_window(self):
  d={**S,"window_minutes":0}; self.assertFalse(analyze({"services":[d]})["services"][0]["valid"])
 def test_over_capacity(self):
  d={**S,"capacity":{"cpu":{"capacity":10,"used":12}}}; self.assertEqual(analyze({"services":[d]})["services"][0]["capacity"]["cpu"]["status"],"REVIEW")
if __name__=="__main__": unittest.main()
