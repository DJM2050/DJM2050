import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from automation_validator import validate

BASE = {"change_id":"CHG-1","approval_status":"approved","approval_gate":True,
        "devices":[{"id":"r1","hostname":"r1.test","platform":"lab","management_address":"192.0.2.1"}],
        "tasks":[{"name":"backup_config","device_id":"r1"}]}

class ValidatorTests(unittest.TestCase):
    def test_valid_plan(self): self.assertTrue(validate(BASE)["valid"])
    def test_duplicate_device(self):
        d={**BASE,"devices":BASE["devices"]*2}; self.assertIn("device IDs must be unique", validate(d)["errors"])
    def test_unapproved_change(self):
        d={**BASE,"approval_status":"pending"}; self.assertFalse(validate(d)["valid"])
    def test_unknown_target(self):
        d={**BASE,"tasks":[{"name":"backup_config","device_id":"missing"}]}; self.assertFalse(validate(d)["valid"])
    def test_disallowed_task(self):
        d={**BASE,"tasks":[{"name":"run_shell","device_id":"r1"}]}; self.assertFalse(validate(d)["valid"])
    def test_missing_approval_gate(self):
        d={**BASE,"approval_gate":False}; self.assertFalse(validate(d)["valid"])

if __name__ == "__main__": unittest.main()
