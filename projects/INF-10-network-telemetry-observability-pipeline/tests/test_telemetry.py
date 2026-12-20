import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from telemetry import assess

class TelemetryTests(unittest.TestCase):
    def test_healthy_sample(self):
        d={"samples":[{"device_id":"a","availability_pct":100,"latency_ms":5,"packet_loss_pct":0,"utilization_pct":20,"errors":0}]}
        self.assertEqual(assess(d)["alert_count"],0)
    def test_latency_alert(self):
        d={"samples":[{"device_id":"a","availability_pct":100,"latency_ms":500,"packet_loss_pct":0,"utilization_pct":20,"errors":0}]}
        self.assertIn("latency_ms", assess(d)["results"][0]["issues"])
    def test_multiple_metric_alerts(self):
        d={"samples":[{"device_id":"a","availability_pct":90,"latency_ms":500,"packet_loss_pct":9,"utilization_pct":99,"errors":90}]}
        self.assertEqual(assess(d)["alert_count"],5)
    def test_custom_threshold(self):
        d={"thresholds":{"latency_max_ms":10},"samples":[{"device_id":"a","availability_pct":100,"latency_ms":11,"packet_loss_pct":0,"utilization_pct":1,"errors":0}]}
        self.assertEqual(assess(d)["alert_count"],1)
    def test_empty_samples(self): self.assertEqual(assess({"samples":[]})["sample_count"],0)
    def test_missing_measurements_fail_safely(self):
        self.assertGreater(assess({"samples":[{"device_id":"a"}]})["alert_count"],0)

if __name__ == "__main__": unittest.main()
