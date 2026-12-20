import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from itsm import process

BASE={"id":"INC-1","summary":"Test incident","priority":"P2","state":"New",
      "transitions":[{"to":"Assigned","role":"agent"},{"to":"In Progress","role":"agent"}]}

class ItsmTests(unittest.TestCase):
    def test_valid_transitions(self): self.assertEqual(process(BASE)["final_state"],"In Progress")
    def test_missing_summary(self):
        d={**BASE,"summary":""}; self.assertFalse(process(d)["accepted"])
    def test_invalid_priority(self):
        d={**BASE,"priority":"P0"}; self.assertFalse(process(d)["accepted"])
    def test_invalid_transition(self):
        d={**BASE,"transitions":[{"to":"Closed","role":"manager"}]}; self.assertFalse(process(d)["accepted"])
    def test_role_authorization(self):
        d={**BASE,"transitions":[{"to":"Assigned","role":"requester"}]}; self.assertFalse(process(d)["accepted"])
    def test_audit_event_count(self): self.assertEqual(len(process(BASE)["events"]),3)

if __name__=="__main__": unittest.main()
