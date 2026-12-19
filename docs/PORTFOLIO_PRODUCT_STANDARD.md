# Portfolio Product Standard

This standard defines how the DJM2050 engineering repositories present themselves as coherent, reviewable products rather than unstructured project collections.

## 1. Required repository entry point

Every major repository README should answer, in this order:

1. **Product identity:** what the repository is, who it serves and the problem domain.
2. **Scope and boundaries:** what is included, excluded and maintained elsewhere.
3. **Architecture:** a rendered Mermaid or SVG view of the major components and trust boundaries.
4. **Capability map:** grouped capabilities with links to their implementation.
5. **Project catalogue:** project names, deliverables and current maturity.
6. **Quick start:** exact prerequisites and commands that are supported by the repository.
7. **Validation evidence:** tests, evaluation reports, CI runs and known limitations.
8. **Operations and governance:** security, privacy, data provenance, human approval and rollback where relevant.
9. **Roadmap:** prioritized gaps, not an unqualified list of aspirations.

## 2. Product documentation set

Use these documents when the repository's scope justifies them:

| Document | Purpose |
|---|---|
| `docs/PRODUCT_BRIEF.md` | Problem, users, value, scope, non-goals and success measures |
| `docs/SOLUTION_ARCHITECTURE.md` | Context, containers, components, interfaces and trust boundaries |
| `docs/END_TO_END_WORKFLOWS.md` | Key user and system workflows, sequence diagrams and failure paths |
| `docs/ENGINEERING_STANDARDS.md` | Code quality, testing, security, data and release standards |
| `docs/VALIDATION_REPORT.md` | Reproducible results, environment, date, evidence and limitations |
| `docs/ROADMAP.md` | Prioritized implementation increments and exit criteria |
| `CHANGELOG.md` | User-visible changes by release |

Do not create empty or boilerplate documents solely to satisfy this list. Add a document when there is substantive repository-specific content.

## 3. Architecture and visual design

- Use one consistent visual language: navy/blue foundations, restrained cyan accents, neutral backgrounds and readable contrast.
- Put one high-level architecture diagram near the top of the README.
- Use separate diagrams for data flow, runtime sequence, deployment topology and governance when they answer different questions.
- Prefer Mermaid for diagrams that should remain editable in GitHub.
- Use SVG assets for polished overview visuals and simple motion; provide meaningful alt text.
- Avoid decorative animation that obscures architecture, accessibility or page performance.
- Label target-state, implemented, simulated and planned components distinctly.

## 4. Engineering evidence and maturity

Every material claim must be traceable to code, tests, a workflow run, a report or a clearly labelled professional experience statement.

Use these maturity labels consistently:

- **Documented:** architecture or requirements are described; no executable implementation is implied.
- **Prototype:** executable reference implementation exists, but its operational suitability is not established.
- **Tested prototype:** defined automated tests pass in a stated environment.
- **Integrated:** interfaces between named components are exercised by repeatable integration tests.
- **Operationally validated:** a representative operational environment, security, reliability and support model have been evaluated.
- **Production operated:** authorized production operation is evidenced; do not use this label for portfolio simulations.

A passing test suite does not prove clinical validity, carrier-grade performance, production readiness or real-world impact.

## 5. Data, security and responsible AI

- Identify synthetic, public, licensed and authorized data separately.
- Never publish customer, patient, employee, network-sensitive or confidential organizational data.
- Document data lineage, licensing, retention and access controls.
- Apply least privilege, secrets management, secure defaults and dependency review.
- Evaluate AI systems for task quality, grounding, privacy, misuse, prompt injection and failure behavior.
- Keep human approval for material or safety-critical actions.
- Provide abstention, rollback and incident handling where the system can affect people or operations.

## 6. Domain separation

Each project has one primary domain owner and repository. Cross-domain integrations are documented as interfaces; they do not justify mixing unrelated project sequences.

| Domain | Canonical repository |
|---|---|
| Telecommunications | [Telecom-ML-AI-Engineering](https://github.com/DJM2050/Telecom-ML-AI-Engineering) |
| Digital health | [digital-health-ai-portfolio](https://github.com/DJM2050/digital-health-ai-portfolio) |
| Enterprise AI / agentic engineering | [BARI_AI_ML_Agentic_Portfolio_v2.2.0](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) |
| AI-native software engineering | [ai-native-engineering-portfoliov1.0](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0) — overlap with the BARI portfolio must be resolved before presenting as an independent body of work |
| Data science | [Data-Science-Project](https://github.com/DJM2050/Data-Science-Project) |
| Enterprise AI operations and voice architecture | [AI_Engineer-Projects](https://github.com/DJM2050/AI_Engineer-Projects) |

## 7. Repository integrity review items

The following items require resolution before the repositories are presented as independent original engineering products:

- **MLEProjects:** its README and Python package metadata identify the project as the team.blue AI Platform, and the repository root did not expose a LICENSE file during the initial review. Confirm source provenance, license compatibility, attribution and permission before republishing or modifying the implementation. Until resolved, do not present it as original work or a personal product.
- **ai-native-engineering-portfoliov1.0:** its current README describes the same 34-project / 35-demo BARI AI engineering portfolio. Clarify whether this is a mirror, historical release, or genuinely distinct implementation; avoid double-counting projects or test evidence.

These are review findings, not legal conclusions. Preserve history and source attribution while resolving them.

## 8. Definition of done for a major repository

A repository is portfolio-ready when its README accurately describes the product, diagrams match the implementation, a reviewer can reproduce the documented quick start, tests and evaluations have traceable evidence, known gaps are visible, and ownership/licensing are clear.
