import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from correlate import correlate
BASE={"window_minutes":5,"events":[{"id":"1","service_id":"s","correlation_key":"c","severity":"warning"},{"id":"2","service_id":"s","correlation_key":"c","severity":"critical"}]}
class CorrelationTests(unittest.TestCase):
 def test_group_events(self): self.assertEqual(correlate(BASE)["group_count"],1)
 def test_preserve_event_ids(self): self.assertEqual(correlate(BASE)["groups"][0]["event_ids"],["1","2"])
 def test_highest_severity(self): self.assertEqual(correlate(BASE)["groups"][0]["severity_label"],"critical")
 def test_separate_services(self):
  d={**BASE,"events":BASE["events"]+[{"id":"3","service_id":"x","correlation_key":"c","severity":"info"}]}; self.assertEqual(correlate(d)["group_count"],2)
 def test_unknown_severity_reported(self):
  d={**BASE,"events":[{"id":"u","service_id":"s","correlation_key":"c","severity":"fatal"}]}; self.assertEqual(correlate(d)["groups"][0]["unknown_severity_event_ids"],["u"])
 def test_empty_events(self): self.assertEqual(correlate({"events":[]})["group_count"],0)
if __name__=="__main__": unittest.main()
