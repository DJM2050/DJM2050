import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from placement import place_workloads


class PlacementTests(unittest.TestCase):
    def data(self):
        return {"hosts":[{"id":"h1","vcpu":8,"memory_gib":32}],
                "workloads":[{"id":"a","vcpu":4,"memory_gib":16},{"id":"b","vcpu":8,"memory_gib":32}]}

    def test_one_workload_placed_and_one_unplaced(self):
        result = place_workloads(self.data())
        self.assertEqual(result["status"], "WARNING")
        self.assertEqual(len(result["placements"]), 1)
        self.assertEqual(result["placements"][0]["workload"], "b")
        self.assertEqual(result["unplaced"], ["a"])

    def test_all_workloads_fit(self):
        data = self.data()
        data["workloads"] = [{"id":"a","vcpu":4,"memory_gib":16}]
        self.assertEqual(place_workloads(data)["status"], "PASS")

    def test_duplicate_host_fails(self):
        data = self.data()
        data["hosts"].append({"id":"h1","vcpu":4,"memory_gib":8})
        self.assertEqual(place_workloads(data)["status"], "FAIL")

    def test_invalid_host_capacity_fails(self):
        data = self.data()
        data["hosts"][0]["vcpu"] = 0
        self.assertEqual(place_workloads(data)["status"], "FAIL")

    def test_duplicate_workload_id_fails(self):
        data = self.data()
        data["workloads"] = [{"id":"x","vcpu":1,"memory_gib":1},{"id":"x","vcpu":1,"memory_gib":1}]
        self.assertEqual(place_workloads(data)["status"], "FAIL")

    def test_oversized_workload_is_unplaced(self):
        data = self.data()
        data["workloads"] = [{"id":"huge","vcpu":100,"memory_gib":1000}]
        self.assertEqual(place_workloads(data)["unplaced"], ["huge"])


if __name__ == "__main__":
    unittest.main()
