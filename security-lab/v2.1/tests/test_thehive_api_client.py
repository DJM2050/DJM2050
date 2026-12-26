import importlib.util
import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.request import Request

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "security-lab/v2.1/integration/thehive_api_client.py"
spec = importlib.util.spec_from_file_location("thehive_api_client", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TheHiveClientTests(unittest.TestCase):
    def setUp(self):
        self.client = module.TheHiveClient("https://thehive.lab", "test-api-key")
        self.alert = {
            "type": "bari-correlated-detection",
            "source": "BARI SOC Integration Lab",
            "sourceRef": "corr-0123456789abcdef",
            "title": "Synthetic alert",
            "description": "Synthetic evidence",
            "severity": 3,
            "tlp": 2,
            "pap": 2,
            "observables": [],
        }
        self.case = {
            "title": "Synthetic case",
            "description": "Analyst reviewed synthetic evidence",
            "severity": 3,
            "tlp": 2,
            "pap": 2,
        }

    def test_requires_https_except_explicit_loopback_test(self):
        with self.assertRaises(ValueError):
            module.TheHiveClient("http://thehive.lab", "key")
        local = module.TheHiveClient(
            "http://127.0.0.1:9999", "key", allow_insecure_loopback=True
        )
        self.assertTrue(local.base_url.startswith("http://127.0.0.1"))

    @patch.object(module, "urlopen")
    def test_create_alert_uses_api_v1_and_bearer_auth(self, mocked):
        response = MagicMock()
        response.read.return_value = b'{"_id":"~alert-1"}'
        mocked.return_value.__enter__.return_value = response
        result = self.client.create_alert(self.alert)
        self.assertEqual(result["_id"], "~alert-1")
        request = mocked.call_args.args[0]
        self.assertIsInstance(request, Request)
        self.assertEqual(request.full_url, "https://thehive.lab/api/v1/alert")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-api-key")

    def test_case_promotion_requires_analyst_approval(self):
        with self.assertRaises(PermissionError):
            self.client.promote_alert_to_case("~alert-1", self.case)
        with self.assertRaises(PermissionError):
            self.client.promote_alert_to_case(
                "~alert-1", self.case, analyst_approved="yes",
                analyst_id="analyst-007", approval_reason="not a boolean approval"
            )

    @patch.object(module, "urlopen")
    def test_approved_promotion_records_analyst_and_reason(self, mocked):
        response = MagicMock()
        response.read.return_value = b'{"_id":"~case-1"}'
        mocked.return_value.__enter__.return_value = response
        result = self.client.promote_alert_to_case(
            "~alert-1", self.case, analyst_approved=True,
            analyst_id="analyst-007", approval_reason="Validated synthetic evidence"
        )
        self.assertEqual(result["_id"], "~case-1")
        request = mocked.call_args.args[0]
        self.assertEqual(request.full_url, "https://thehive.lab/api/v1/alert/~alert-1/case")
        payload = json.loads(request.data.decode("utf-8"))
        self.assertIn("analyst-007", payload["description"])
        self.assertIn("Validated synthetic evidence", payload["description"])

    def test_rejects_missing_alert_fields(self):
        with self.assertRaises(ValueError):
            self.client.create_alert({"title": "incomplete"})


if __name__ == "__main__":
    unittest.main()
