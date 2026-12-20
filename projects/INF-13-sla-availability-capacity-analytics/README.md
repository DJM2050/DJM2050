# INF-13 · SLA, Availability & Capacity Analytics

**Status:** Runnable Python reference prototype · synthetic service records · automated tests

Calculates availability, SLA attainment and capacity headroom from declared reporting windows, downtime minutes and resource snapshots.

```bash
python -m unittest discover -s projects/INF-13-sla-availability-capacity-analytics/tests -v
python projects/INF-13-sla-availability-capacity-analytics/src/analytics.py projects/INF-13-sla-availability-capacity-analytics/examples/service_metrics.json
```

Availability is computed as (window minutes − downtime minutes) / window minutes × 100. Capacity headroom is (capacity − used) / capacity × 100. Thresholds are input data. No live monitoring, billing, ticketing or SLA contract integration is provided. Synthetic examples are not measured service performance.
