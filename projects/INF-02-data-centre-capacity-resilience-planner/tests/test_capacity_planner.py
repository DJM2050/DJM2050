import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from capacity_planner import evaluate  # noqa: E402


def scenario(used=50):
    return {
        "capacity": {"vcpu": 100, "memory_gib": 100, "storage_gib": 100, "power_kw": 100},
        "demand": {"vcpu": used, "memory_gib": used, "storage_gib": used, "power_kw": used},
        "thresholds": {"warning_pct": 80, "maximum_pct": 100},
    }


class CapacityPlannerTests(unittest.TestCase):
    def test_normal_capacity_passes(self):
        self.assertEqual(evaluate(scenario(50))["status"], "PASS")

    def test_warning_threshold(self):
        self.assertEqual(evaluate(scenario(85))["status"], "WARNING")

    def test_over_capacity_fails(self):
        self.assertEqual(evaluate(scenario(105))["status"], "FAIL")

    def test_negative_demand_fails(self):
        data = scenario()
        data["demand"]["vcpu"] = -1
        self.assertEqual(evaluate(data)["status"], "FAIL")

    def test_zero_capacity_fails(self):
        data = scenario()
        data["capacity"]["memory_gib"] = 0
        self.assertEqual(evaluate(data)["status"], "FAIL")

    def test_headroom_is_calculated(self):
        result = evaluate(scenario(25))
        self.assertEqual(result["resources"]["vcpu"]["headroom"], 75.0)


if __name__ == "__main__":
    unittest.main()
