import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from placement_finops import rank


class FinOpsTests(unittest.TestCase):
    def sample(self):
        return {"id":"w","monthly_budget":1000,"required_capabilities":["db"],"allowed_regions":["r1"],
                "max_latency_score":50,"options":[{"id":"a","region":"r1","monthly_cost":500,"latency_score":20,"capabilities":["db"]},
                {"id":"b","region":"r2","monthly_cost":300,"latency_score":10,"capabilities":["db"]}]}

    def test_feasible_option_selected(self):
        self.assertEqual(rank(self.sample())["ranked_options"][0]["option"], "a")

    def test_region_constraint_rejects(self):
        self.assertEqual(rank(self.sample())["rejected_options"][0]["option"], "b")

    def test_missing_capability_rejects(self):
        data = self.sample()
        data["options"][0]["capabilities"] = []
        self.assertEqual(rank(data)["status"], "WARNING")

    def test_budget_exceeded_rejects(self):
        data = self.sample()
        data["options"][0]["monthly_cost"] = 2000
        self.assertEqual(rank(data)["status"], "WARNING")

    def test_latency_constraint_rejects(self):
        data = self.sample()
        data["options"][0]["latency_score"] = 60
        self.assertEqual(rank(data)["status"], "WARNING")

    def test_invalid_budget_fails(self):
        data = self.sample()
        data["monthly_budget"] = -1
        self.assertEqual(rank(data)["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
