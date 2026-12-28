# SEC-12 — Software Supply Chain Assurance

**Status:** CI-tested v0.1 reference prototype. Offline assessment only; it does not run scanners, query vulnerability databases, sign artifacts, approve releases or remediate dependencies.

## Purpose

SEC-12 turns two common software-supply-chain outputs into a deterministic release-policy report:

- CycloneDX JSON SBOM (1.4–1.6 supported subset) for component inventory.
- Trivy JSON report for vulnerability findings.

The assessor validates input shape, rejects empty/duplicate SBOM component inventories, bounds input documents to 20 MiB, counts findings by severity, applies a configurable severity threshold and preserves SHA-256 hashes of both input documents. Unknown severities fail closed.

## Quick start

Requires Python 3.11+ and uses only the standard library.

    python assess.py --sbom fixtures/sbom.cdx.json --trivy fixtures/trivy-report.json --output build/assessment.json --fail-on HIGH

Exit codes:
- 0: policy passed.
- 1: invalid input or I/O error.
- 2: policy failed at the configured threshold.

Run tests:

    python -m unittest discover -s tests -v

## Integration pattern

    Source / Build
       |
       +--> Syft or Trivy SBOM generation ----> CycloneDX JSON
       |
       +--> Trivy vulnerability scan ---------> Trivy JSON
                                                  |
                                          SEC-12 assessor
                                                  |
                              +-------------------+------------------+
                              |                                      |
                        Policy report                         CI release gate
                              |                                      |
                      Evidence archive                     Human release approval

The scanner tools are external upstream projects. SEC-12 consumes their exported files and does not claim to replace Syft, Trivy, Grype, OSV-Scanner, Dependabot or GitHub dependency review.

## Controls and limitations

- No network access, subprocess execution, scanner invocation or package installation occurs in the assessor.
- Inputs are treated as untrusted JSON; malformed shapes fail closed and each input is limited to 20 MiB.
- Raw input files are hashed so the assessment can be tied to exact evidence.
- The current policy is severity-only. It does not yet evaluate exploitability, reachability, VEX, license obligations, package provenance, malicious packages or exception expiry.
- CycloneDX support is a validated subset, not a complete schema validator.
- The report does not establish that a build is safe; it only records the policy decision over supplied evidence.
- Do not place secrets, private package URLs or confidential source metadata in public fixtures.

## Roadmap

1. Add SPDX/CycloneDX schema validation and richer component/license metadata.
2. Add VEX status and exception expiry with owner and justification.
3. Add signed attestations and provenance verification (in-toto/SLSA).
4. Add policy packs for container, IaC and Kubernetes scan results.
5. Publish immutable release evidence and SBOM artifacts from CI.

See [SEC-12 engineering design](../../docs/SEC12_SOFTWARE_SUPPLY_CHAIN_ASSURANCE.md) and [competitive benchmark](../../docs/CYBERSECURITY_COMPETITIVE_BENCHMARK_2026.md).
