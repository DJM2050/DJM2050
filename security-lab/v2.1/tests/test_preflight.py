import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "security-lab/v2.1/integration/preflight.py"
spec = importlib.util.spec_from_file_location("preflight", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PreflightTests(unittest.TestCase):
    def test_accepts_documented_component_floor(self):
        result = module.assess("x86_64", 8, 32, 320, 2)
        self.assertTrue(result["component_floor_passed"])

    def test_rejects_arm_for_security_onion_host(self):
        result = module.assess("aarch64", 16, 64, 1000, 4)
        self.assertFalse(result["component_floor_passed"])
        self.assertFalse(result["checks"]["architecture"])

    def test_rejects_insufficient_ram_and_storage(self):
        result = module.assess("x86_64", 8, 16, 200, 2)
        self.assertFalse(result["component_floor_passed"])
        self.assertFalse(result["checks"]["memory_gib"])
        self.assertFalse(result["checks"]["free_storage_gib"])

    def test_rejects_single_interface(self):
        result = module.assess("x86_64", 8, 32, 320, 1)
        self.assertFalse(result["checks"]["network_interfaces"])


if __name__ == "__main__":
    unittest.main()
