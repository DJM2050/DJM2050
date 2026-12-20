# INF-10 · Network Telemetry & Observability Pipeline

**Status:** Runnable Python reference prototype · synthetic telemetry · automated tests

## Purpose
Normalize time-series-like network observations into per-device health assessments. Each measurement is compared with explicit thresholds and emits traceable alerts.

## Run
```bash
python -m unittest discover -s projects/INF-10-network-telemetry-observability-pipeline/tests -v
python projects/INF-10-network-telemetry-observability-pipeline/src/telemetry.py projects/INF-10-network-telemetry-observability-pipeline/examples/telemetry.json
```

## Metrics
Availability percentage, latency in milliseconds, packet loss percentage, interface utilization percentage and error count. Thresholds are illustrative and configurable in the input file.

## Limitations
The pipeline reads local JSON only. It does not scrape SNMP, stream gNMI/NetFlow, integrate Prometheus/Grafana, infer root cause or represent live carrier/network performance. Synthetic values are not operational evidence.
