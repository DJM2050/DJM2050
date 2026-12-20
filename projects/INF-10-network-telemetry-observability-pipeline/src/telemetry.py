"""Threshold-based assessment of synthetic network telemetry."""
import json, sys
from pathlib import Path

DEFAULTS = {"availability_min": 99.0, "latency_max_ms": 100.0, "packet_loss_max_pct": 1.0,
            "utilization_max_pct": 85.0, "errors_max": 10}

def assess(data):
    limits = {**DEFAULTS, **data.get("thresholds", {})}
    alerts, results = [], []
    for point in data.get("samples", []):
        checks = [
            ("availability", point.get("availability_pct", 0) >= limits["availability_min"], "below minimum"),
            ("latency_ms", point.get("latency_ms", 0) <= limits["latency_max_ms"], "above maximum"),
            ("packet_loss_pct", point.get("packet_loss_pct", 0) <= limits["packet_loss_max_pct"], "above maximum"),
            ("utilization_pct", point.get("utilization_pct", 0) <= limits["utilization_max_pct"], "above maximum"),
            ("errors", point.get("errors", 0) <= limits["errors_max"], "above maximum"),
        ]
        issues = []
        for metric, passed, reason in checks:
            if not passed:
                alert = {"device_id": point.get("device_id"), "metric": metric, "reason": reason, "value": point.get(metric)}
                alerts.append(alert); issues.append(metric)
        results.append({"device_id": point.get("device_id"), "status": "ALERT" if issues else "OK", "issues": issues})
    return {"sample_count": len(results), "alert_count": len(alerts), "results": results, "alerts": alerts}

def main(path):
    result = assess(json.loads(Path(path).read_text(encoding="utf-8")))
    print(json.dumps(result, indent=2))
    return 0 if result["alert_count"] == 0 else 2

if __name__ == "__main__": raise SystemExit(main(sys.argv[1]))
