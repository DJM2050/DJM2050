import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from architecture_workbench import validate_model  # noqa: E402


def component(cid, dependencies=None):
    return {"id": cid, "name": cid, "layer": "infrastructure", "kind": "service",
            "criticality": "medium", "owner": "platform", "depends_on": dependencies or []}


class ArchitectureWorkbenchTests(unittest.TestCase):
    def test_valid_graph(self):
        result = validate_model({"components": [component("app", ["db"]), component("db")]})
        self.assertTrue(result["valid"])
        self.assertEqual(result["dependency_count"], 1)

    def test_missing_dependency_is_error(self):
        result = validate_model({"components": [component("app", ["missing"])]})
        self.assertFalse(result["valid"])
        self.assertTrue(any("does not exist" in item for item in result["errors"]))

    def test_duplicate_ids_are_error(self):
        result = validate_model({"components": [component("x"), component("x")]})
        self.assertFalse(result["valid"])
        self.assertTrue(any("Duplicate" in item for item in result["errors"]))

    def test_cycle_is_error(self):
        result = validate_model({"components": [component("a", ["b"]), component("b", ["a"])]})
        self.assertFalse(result["valid"])
        self.assertTrue(any("cycle" in item.lower() for item in result["errors"]))

    def test_invalid_layer_is_error(self):
        item = component("x")
        item["layer"] = "magic"
        self.assertFalse(validate_model({"components": [item]})["valid"])

    def test_isolated_component_is_warning(self):
        result = validate_model({"components": [component("standalone")]})
        self.assertTrue(result["valid"])
        self.assertTrue(result["warnings"])


if __name__ == "__main__":
    unittest.main()
