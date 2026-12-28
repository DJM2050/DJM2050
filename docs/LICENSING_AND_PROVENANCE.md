# Licensing and Third-Party Provenance Policy

## Current repository status

**No repository-wide open-source licence has been selected or declared.** Do not assume that public visibility grants permission to reuse, redistribute, modify or commercialize original BARI/DJM2050 code, documentation, diagrams or fixtures. The repository owner must choose and add a licence before inviting broad external reuse.

This is an explicit legal/ownership decision and has not been made by automation.

## Third-party references and dependencies

- Upstream products such as Wazuh, Sigma, Zeek, Suricata, OpenCTI, MISP, osquery, Velociraptor, Falco, Tetragon, Tracecat, DFIR-IRIS and Shuffle are linked as references; upstream source code is not represented as BARI-owned.
- Do not copy upstream rules, signatures, datasets, diagrams, logos or documentation without reviewing the original licence and attribution requirements.
- SEC-04's optional pySigma dependency is pinned to version 2.5.0 and is licensed upstream under LGPL-2.1-only. It is installed as a dependency and is not vendored into this repository.
- Third-party actions, packages, container images and data schemas must be version-pinned where practical and reviewed before production use.

## Required evidence for new dependencies

For each new runtime or build dependency, record:

- package/repository name and exact version;
- source URL and maintainer;
- SPDX licence identifier and any attribution/source obligations;
- direct/transitive status;
- security advisory and maintenance status;
- reason for inclusion and alternatives considered.

## Before a dedicated open-source release

1. Select an explicit licence with the rights holder.
2. Inventory all code, rules, data, diagrams, icons, fonts, container images and workflows.
3. Record third-party notices and provenance.
4. Add SPDX headers or notices where required.
5. Generate an SBOM for release artifacts. A scheduled CI workflow now audits Python dependencies and emits CycloneDX 1.6 SBOMs for SEC-04, SEC-06, SEC-09 and SEC-11. The 2026-12-28 run passed with zero known third-party package vulnerabilities in these environments. Editable local project distributions are not on PyPI and are not audited by pip-audit; the SBOM captures installed components. This does not yet cover every repository project or release artifact.
6. Define a process for dependency updates, vulnerability response and removal of unmaintained components.

No licence or release grant is implied by this policy.
