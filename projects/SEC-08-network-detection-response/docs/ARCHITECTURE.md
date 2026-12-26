# SEC-08 Architecture — Network Detection & Response

## High-level design

Local Zeek conn-style and Suricata EVE-style JSON records are validated and normalized into a common network-event contract. Deterministic checks identify high-severity IDS alerts and high destination fan-out, then preserve input event IDs in the result.

~~~mermaid
flowchart LR
  A[Zeek conn JSON] --> C[Format adapter]
  B[Suricata EVE JSON] --> C
  C --> D[IP / port / timestamp validation]
  D --> E[Common event model]
  E --> F[Alert and fan-out correlation]
  F --> G[Evidence-linked findings]
  G --> H[Analyst triage]
~~~

## Detection rules

| Rule | Logic | Output |
|---|---|---|
| NDR-001 | Suricata alert severity 1 or 2 | High/critical finding with source event ID |
| NDR-002 | One source IP has at least three distinct destination IPs in the supplied replay | Medium fan-out indicator with contributing event IDs |

## Data contract

Each supported format must provide event identity, timestamp, source and destination IP, destination port and protocol. Zeek-style events use orig/resp fields; Suricata-style events use src/dest fields and optional alert metadata. IPs and ports are validated before normalization.

## Limitations

No packet capture, live interface monitoring, DNS parsing, TLS fingerprinting, flow storage, time-window engine, response orchestration or production Zeek/Suricata connector is implemented. Fan-out is computed over the supplied batch, not a rolling production time window.
