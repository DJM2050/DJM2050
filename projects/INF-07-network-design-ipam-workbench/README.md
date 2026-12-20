# INF-07 — Network Design & IP Address Management Workbench

**Status:** Runnable reference prototype · **Runtime:** Python 3.10+ · Standard library

## Purpose
Validate IPv4 network allocation records using Python's `ipaddress` library. Detects malformed CIDRs, duplicate network identifiers, overlapping subnets and invalid allocation metadata; reports usable address capacity.

## Run
```bash
python -m unittest discover -s projects/INF-07-network-design-ipam-workbench/tests -v
python projects/INF-07-network-design-ipam-workbench/src/ipam.py projects/INF-07-network-design-ipam-workbench/examples/site_networks.json
```

## Scope
This is an offline IPAM data-quality workbench. It does not configure routers, switches, firewalls, VLANs or DHCP services. It does not discover live networks. Example allocations are synthetic.
