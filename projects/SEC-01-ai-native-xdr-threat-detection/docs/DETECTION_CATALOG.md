# SEC-01 Detection Catalog

All rules in this catalog are illustrative defensive analytics. They are not vendor signatures or validated indicators of compromise.

| Rule ID | Name | Data required | Logic | Severity | Known limitations |
|---|---|---|---|---|---|
| SEC01-IAM-001 | Repeated failures then privileged success | Authentication events with actor, outcome and privileged attribute | At least three failed authentications followed by privileged success for the same actor within 15 minutes | High | Does not yet distinguish source IP, MFA state, geolocation or expected automation |
| SEC01-ENDPOINT-001 | Web process launches interpreter | Process event with parent and child process | Web-facing parent launches shell or script interpreter | High | Requires reliable process lineage; legitimate diagnostics can trigger |
| SEC01-DATA-001 | High-volume sensitive data access | Database/data-access event with sensitivity label and record count | Successful access of at least 1,000 records from an explicitly sensitive asset | High | Threshold must be calibrated by workload and data owner |

## Rule lifecycle

1. Define the threat hypothesis and required telemetry.
2. Specify the normalized event contract.
3. Implement deterministic logic with explicit rationale.
4. Add positive, negative and boundary tests.
5. Replay against labeled synthetic or authorized historical data.
6. Measure precision, recall, false-positive rate and detection latency.
7. Review with a detection engineer and service owner.
8. Version and deploy through controlled change management.
9. Monitor drift, alert volume and missed detections.

## Required future rule metadata

A production rule should include a stable ID, version, author, owner, description, ATT&CK mapping, data-source dependencies, severity rationale, suppression policy, test fixtures, expected alert volume, expiration/review date and rollback reference.
