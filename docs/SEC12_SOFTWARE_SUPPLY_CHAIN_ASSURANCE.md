# SEC-12 — Software Supply Chain Assurance: Engineering Design

**Version:** 0.1  
**Status:** CI-testable offline reference implementation  
**Owner:** BARI cybersecurity engineering portfolio  
**Scope:** assessment of externally generated CycloneDX SBOM and Trivy JSON evidence

## 1. Problem and positioning

Mature tools such as Trivy, Syft, Grype, OSV-Scanner, Dependabot and GitHub dependency review each cover parts of software supply-chain risk. SEC-12 does not replace scanners or package managers. It supplies a small, deterministic policy/evidence layer that can be embedded in the portfolio's CI and later expanded into a signed release-assurance workflow.

## 2. Architecture

```mermaid
flowchart LR
  A[Build / Container / IaC] --> B[Syft or Trivy SBOM export]
  A --> C[Trivy vulnerability report]
  B --> D[SEC-12 input validation]
  C --> D
  D --> E[Inventory + severity policy]
  E --> F[Assessment JSON + input hashes]
  F --> G[CI policy gate]
  F --> H[Evidence artifact]
  G --> I[Human release approval]
```

The current CLI is offline and standard-library-only. It validates a bounded CycloneDX component subset, parses Trivy JSON findings, rejects duplicate component identities, fails closed on unknown severities and emits a machine-readable assessment with SHA-256 digests of both inputs.

## 3. Data contracts

- Input A: CycloneDX JSON, specVersion 1.4, 1.5 or 1.6; supported subset requires a root object, component array and component type/name/version.
- Input B: Trivy JSON report with Results and optional Vulnerabilities arrays.
- Output: bari.sec12.assessment/v1.
- Finding identity: source vulnerability identifier plus package, installed version, target and advisory URL.
- Evidence identity: SHA-256 of exact input bytes. The report intentionally does not claim a signed or immutable provenance chain.

## 4. Policy semantics

The default gate blocks CRITICAL findings. A configurable threshold may be set to HIGH, MEDIUM, LOW or UNKNOWN. UNKNOWN severity always blocks regardless of the selected threshold. This is a conservative fail-closed rule. The policy does not infer exploitability or reachability.

## 5. Threat model and controls

| Threat | Control in v0.1 | Remaining work |
|---|---|---|
| Malformed or adversarial JSON | Strict root/array/object checks; no dynamic evaluation | Full schema validation and parser fuzzing |
| Duplicate component references | Reject duplicate SBOM identity | Component graph / dependency relationship validation |
| Unknown severity bypass | Unknown severity blocks policy | VEX and vendor-specific severity mapping |
| Evidence substitution | Hash exact input bytes | Signed attestations, trusted timestamps and remote immutable storage |
| Scanner output overclaim | Consumes reports only; never invokes scanner | Pin scanner versions and capture scan configuration in CI |
| Secret or private metadata leakage | Synthetic fixtures; no source document copy in output | Redaction profiles and data classification |
| False assurance from incomplete data | Scope and limitations explicit | Completeness gates and source freshness policy |

## 6. Acceptance criteria

- [x] Python standard-library implementation.
- [x] CycloneDX 1.4–1.6 bounded inventory parsing.
- [x] Trivy JSON vulnerability extraction.
- [x] Duplicate component rejection.
- [x] Non-empty component inventory requirement and 20 MiB input ceiling.
- [x] Severity threshold with unknown severity fail-closed.
- [x] Input SHA-256 provenance.
- [x] Unit tests and synthetic CI evidence artifact.
- [ ] Full CycloneDX schema validation.
- [ ] SPDX SBOM support.
- [ ] VEX and exception workflow with owner, reason and expiry.
- [ ] License-policy evaluation.
- [ ] Signed in-toto/SLSA provenance and verification.
- [ ] Trivy/Syft scanner execution in a separate pinned, permission-limited CI job.
- [ ] Release attestations and immutable evidence retention.

## 7. Operational boundary

A successful SEC-12 result means only that the supplied documents passed this policy. It does not mean the source code, image, build process or deployment is secure. Scanner completeness, signature verification, provenance, vulnerability reachability and business risk remain separate controls.
