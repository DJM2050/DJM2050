# Security Policy

## Scope

This repository contains defensive security engineering prototypes, synthetic telemetry, integration contracts and documentation. Individual projects may have different maturity and deployment boundaries; review each project's README and threat model.

## Reporting a vulnerability

Do not disclose an unpatched vulnerability in a public issue, discussion, pull request or social post.

If GitHub private vulnerability reporting is enabled for this repository, use the repository's **Report a vulnerability** function to submit a private advisory. If that function is unavailable, contact the repository owner through an established private channel before sharing technical details. Do not include secrets, customer data or sensitive production evidence in the initial report.

Include, where safe:

- affected path, component and version/commit;
- impact and realistic attack preconditions;
- a minimal reproduction using synthetic data;
- suggested mitigation, if known.

## Response expectations

The repository is maintained on a best-effort basis. No formal response-time SLA is currently offered. The maintainer will assess severity, scope, affected versions and remediation options, and will coordinate disclosure where practical.

## Supported versions

Unless a project README states otherwise, only the current default-branch state is considered maintained. Historical prototypes may be unsupported.

## Safe testing

Only test systems and data you own or are explicitly authorized to assess. Do not use these prototypes to execute unauthorized collection, exploitation, persistence, disruption or response actions.
