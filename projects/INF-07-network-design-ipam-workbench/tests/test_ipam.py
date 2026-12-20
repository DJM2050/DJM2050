import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ipam import validate


class IPAMTests(unittest.TestCase):
    def test_non_overlapping_networks_pass(self):
        data = {"networks":[{"id":"a","cidr":"10.0.1.0/24"},{"id":"b","cidr":"10.0.2.0/24"}]}
        self.assertEqual(validate(data)["status"], "PASS")

    def test_overlapping_networks_fail(self):
        data = {"networks":[{"id":"a","cidr":"10.0.0.0/16"},{"id":"b","cidr":"10.0.1.0/24"}]}
        self.assertEqual(validate(data)["status"], "FAIL")

    def test_invalid_cidr_fails(self):
        data = {"networks":[{"id":"a","cidr":"10.0.0.999/24"}]}
        self.assertEqual(validate(data)["status"], "FAIL")

    def test_duplicate_id_fails(self):
        data = {"networks":[{"id":"a","cidr":"10.0.1.0/24"},{"id":"a","cidr":"10.0.2.0/24"}]}
        self.assertEqual(validate(data)["status"], "FAIL")

    def test_ipv6_rejected(self):
        data = {"networks":[{"id":"v6","cidr":"2001:db8::/64"}]}
        self.assertEqual(validate(data)["status"], "FAIL")

    def test_usable_hosts_counted(self):
        data = {"networks":[{"id":"a","cidr":"10.0.1.0/24"}]}
        self.assertEqual(validate(data)["networks"][0]["usable_hosts"], 254)


if __name__ == "__main__":
    unittest.main()
