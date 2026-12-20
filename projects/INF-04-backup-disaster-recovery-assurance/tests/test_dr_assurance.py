import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from dr_assurance import assess


class DisasterRecoveryTests(unittest.TestCase):
    def sample(self):
        return {"workloads":[{"id":"svc","rpo_minutes":60,"rto_minutes":120,
                "backup_age_minutes":30,"declared_restore_minutes":90,"restore_test_passed":True}]}

    def test_objectives_met(self):
        self.assertEqual(assess(self.sample())["status"], "PASS")

    def test_rpo_gap(self):
        data = self.sample()
        data["workloads"][0]["backup_age_minutes"] = 90
        self.assertEqual(assess(data)["status"], "WARNING")

    def test_rto_gap(self):
        data = self.sample()
        data["workloads"][0]["declared_restore_minutes"] = 180
        self.assertEqual(assess(data)["status"], "WARNING")

    def test_restore_test_not_passed(self):
        data = self.sample()
        data["workloads"][0]["restore_test_passed"] = False
        self.assertEqual(assess(data)["status"], "WARNING")

    def test_duplicate_ids_fail(self):
        data = self.sample()
        data["workloads"].append(data["workloads"][0])
        self.assertEqual(assess(data)["status"], "FAIL")

    def test_negative_time_fails(self):
        data = self.sample()
        data["workloads"][0]["rpo_minutes"] = -1
        self.assertEqual(assess(data)["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
