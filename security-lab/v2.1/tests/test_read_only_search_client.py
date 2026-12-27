import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "security-lab/v2.1/integration/read_only_search_client.py"
SPEC = importlib.util.spec_from_file_location("security_lab_v21_read_only_client", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)
ReadOnlySearchClient = MODULE.ReadOnlySearchClient
SearchClientError = MODULE.SearchClientError


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit=-1):
        return self.payload[:limit]


class ReadOnlySearchClientTests(unittest.TestCase):
    def client(self, **kwargs):
        return ReadOnlySearchClient(
            "https://indexer.example.test", "reader", "secret", **kwargs
        )

    def test_requires_tls_except_explicit_loopback_test(self):
        with self.assertRaises(ValueError):
            ReadOnlySearchClient("http://indexer.example.test", "u", "p")
        client = ReadOnlySearchClient(
            "http://127.0.0.1:9200", "u", "p", allow_insecure_loopback=True
        )
        self.assertEqual(client.base_url, "http://127.0.0.1:9200")

    def test_rejects_unbounded_or_malformed_index_patterns(self):
        for index in ("*", "_all", "../secret", "bad index", "-hidden", "a..b"):
            with self.subTest(index=index), self.assertRaises(ValueError):
                self.client().search(index, {"match_all": {}})

    def test_enforces_page_and_search_after_contract(self):
        client = self.client()
        with self.assertRaises(ValueError):
            client.search("wazuh-events-v5-*", {"match_all": {}}, size=501)
        with self.assertRaises(ValueError):
            client.search("wazuh-events-v5-*", {"match_all": {}}, search_after=["x"])
        with self.assertRaises(ValueError):
            client.search("wazuh-events-v5-*", {"match_all": {}}, size=True)

    @patch("security_lab_v21_read_only_client.urlopen")
    def test_posts_only_to_search_endpoint_with_auth_and_pagination(self, mocked):
        mocked.return_value = FakeResponse(
            json.dumps({"hits": {"hits": [{"_id": "1", "_source": {"message": "test"}}]}}).encode()
        )
        client = self.client()
        result = client.search(
            "wazuh-events-v5-*",
            {"range": {"@timestamp": {"gte": "now-5m"}}},
            size=25,
            sort=[{"@timestamp": "asc"}, {"_id": "asc"}],
            search_after=["2026-12-27T00:00:00Z", "1"],
        )
        request = mocked.call_args.args[0]
        self.assertEqual(request.method, "POST")
        self.assertTrue(request.full_url.endswith("/wazuh-events-v5-*/_search"))
        self.assertIn("Basic ", request.get_header("Authorization"))
        body = json.loads(request.data)
        self.assertEqual(body["size"], 25)
        self.assertEqual(body["search_after"][1], "1")
        self.assertEqual(len(result["hits"]["hits"]), 1)

    @patch("security_lab_v21_read_only_client.urlopen")
    def test_rejects_oversized_response(self, mocked):
        mocked.return_value = FakeResponse(b"x" * 2048)
        client = self.client(max_response_bytes=1024)
        with self.assertRaises(SearchClientError):
            client.search("wazuh-events-v5-*", {"match_all": {}})

    @patch("security_lab_v21_read_only_client.urlopen")
    def test_rejects_non_search_response(self, mocked):
        mocked.return_value = FakeResponse(b'{"acknowledged":true}')
        with self.assertRaises(SearchClientError):
            self.client().search("wazuh-events-v5-*", {"match_all": {}})


if __name__ == "__main__":
    unittest.main()
