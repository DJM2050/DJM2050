import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "security-lab/v2.1/integration/run_demo.py"
spec = importlib.util.spec_from_file_location("run_demo", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DemoPipelineTests(unittest.TestCase):
    def test_full_fixture_pipeline_and_idempotent_replay(self):
        fixtures = ROOT / "security-lab/v2.1/fixtures"
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            first = module.run_pipeline(fixtures, output)
            second = module.run_pipeline(fixtures, output)
            self.assertEqual(first["source_events_normalized"], 3)
            self.assertEqual(first["case_drafts_created"], 2)
            self.assertEqual(first["correlation_groups"], 2)
            self.assertEqual(first["correlated_multi_source_groups"], 1)
            self.assertEqual(first["duplicate_groups_skipped"], 0)
            self.assertEqual(second["case_drafts_created"], 0)
            self.assertEqual(second["duplicate_groups_skipped"], 2)
            self.assertFalse(first["remote_services_contacted"])
            self.assertFalse(first["response_actions_executed"])
            self.assertEqual(len(Path(first["case_drafts"]).read_text().splitlines()), 2)
            for event_file in first["event_files"]:
                self.assertIsInstance(__import__("json").loads(Path(event_file).read_text()), dict)
            groups = __import__("json").loads(Path(first["correlation_groups_file"]).read_text())
            self.assertEqual(sorted(len(group["events"]) for group in groups), [1, 2])


if __name__ == "__main__":
    unittest.main()
