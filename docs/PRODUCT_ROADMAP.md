# Product Roadmap — Industrial HMI Monitor

**Product concept:** Industrial HMI Monitoring and Water Treatment Analytics Platform  
**Current maturity:** Single-device proof of concept  
**Roadmap status:** Proposed sequence; dates and commitments are not yet approved

## 1. Product vision

Develop a secure, maintainable industrial monitoring platform that connects approved HMI/PLC data sources to engineering dashboards, historical records, operational events, and validated process analytics.

The product direction is to move beyond a one-device Modbus demonstration toward practical monitoring and analytics for water and wastewater treatment systems, while preserving the existing PLC/SCADA control architecture and safety boundaries.

## 2. Product principles

- Monitoring and visibility before command capability.
- PLC and safety systems remain authoritative for control and protection.
- Engineering units, scaling, and tag mappings must be traceable.
- Data quality and stale-state handling are first-class functions.
- Security and identity are designed into the product, not added as cosmetic UI features.
- Every KPI has a controlled definition and validation evidence.
- Release readiness is based on test evidence, not feature count.
- Start with a reliable single-device product before introducing multi-device complexity.

## 3. Current baseline

The prototype currently demonstrates:
- Delta DOP-107EV Modbus TCP connection.
- One holding-register temperature read.
- One coil state read.
- Basic scaling and plausibility check.
- Streamlit live dashboard.
- SQLite sample, alarm, and audit tables.
- Basic high/low threshold events and acknowledgement.
- CSV export.
- Optional coil write/read-back, disabled by default.
- Technical documentation and basic GitHub Actions checks.

The prototype does not yet provide authenticated user identity, RBAC, a production alarm lifecycle, independent background acquisition, multi-device management, validated water-treatment KPIs, formal FAT/SAT, or a completed security assessment.

## 4. Development phases

### Phase 1 — Engineering hardening

**Objective:** Make the current single-device monitoring workflow more predictable and testable.

Work packages:
- Reconnect when endpoint configuration changes.
- Validate Modbus response types and payload lengths.
- Add explicit quality and stale-data age.
- Improve connection diagnostics and structured logging.
- Validate all user-entered configuration values.
- Separate protocol, conversion, persistence, and alarm logic into testable modules.
- Add unit tests for conversion, alarms, persistence, and error handling.
- Add simulated Modbus integration tests.
- Test database lock, disk full, and restart behavior.

**Exit evidence:** Automated tests, reproducible fault tests, reviewed tag mapping, and documented test results.

### Phase 2 — Cybersecurity and access governance

**Objective:** Establish controlled access and secure operation.

Work packages:
- Named authenticated users.
- Viewer, operator, and administrator roles.
- Authorization enforced at the service layer.
- Session timeout and secure configuration.
- Host and network hardening guidance.
- Protected logs and database.
- Backup and restore procedure.
- Dependency review and vulnerability scanning.
- Security review of command path.

**Exit evidence:** Access-control test report, security review, network approval, backup/restore record, and documented residual risks.

### Phase 3 — Monitoring product maturity

**Objective:** Provide reliable operational monitoring for a controlled pilot.

Work packages:
- Independent acquisition worker.
- Device health and communication dashboard.
- Tag registry and configuration versioning.
- Data-quality state model.
- Alarm deadband, delay, priority, and lifecycle.
- Trend filters and export reconciliation.
- Service supervision and restart behavior.
- Installation and configuration procedure.
- Operator and maintenance documentation.

**Exit evidence:** Stable pilot operation, usability feedback, soak-test evidence, and approved operational support process.

### Phase 4 — Multi-device and protocol expansion

**Objective:** Extend from one HMI to multiple approved industrial data sources.

Potential work packages:
- Device registry and per-device configuration.
- Independent polling workers and failure isolation.
- Multi-device dashboard and area/asset filtering.
- Modbus TCP and additional protocol adapters based on requirements.
- Centralized data service.
- Database performance and retention design.
- Site and plant configuration management.

**Exit evidence:** Load, isolation, resilience, and cybersecurity testing at the agreed device count and polling rate.

### Phase 5 — Water and wastewater analytics

**Objective:** Deliver process-relevant engineering indicators using validated plant data.

Potential modules:

**SWRO desalination**
- Feed, permeate, and concentrate flow monitoring.
- Feed, interstage, and discharge pressure.
- Conductivity and temperature monitoring.
- Recovery calculation.
- Salt rejection calculation.
- High-pressure pump energy and specific energy consumption.
- Train-wise performance comparison.

**Aeration and wastewater**
- DO and NH4 trend monitoring.
- Blower power and runtime.
- Airflow and process response.
- ABAC operating indicators.
- DO setpoint and measured-value tracking.
- NH4 compliance trend and process stability indicators.

**Asset and operations**
- Equipment runtime.
- Alarm frequency and downtime.
- Energy consumption trends.
- Maintenance event correlation.
- Operator intervention and event history.

Every KPI requires a documented formula, units, source tags, data-quality rules, validation dataset, and process-owner approval. Do not market an unvalidated calculation as a validated process result.

### Phase 6 — Productization and controlled release

**Objective:** Prepare a supportable product release.

Work packages:
- Versioned installer or deployment package.
- Configuration wizard and diagnostics.
- Release notes and compatibility matrix.
- Software bill of materials where required.
- Signed or integrity-checked release artifacts.
- Operator, engineering, and maintenance manuals.
- Backup, restore, and rollback procedures.
- FAT/SAT templates and acceptance evidence.
- Support ownership, defect handling, and lifecycle policy.

**Exit evidence:** Approved release package, completed acceptance tests, security sign-off, training records, and support handover.

## 5. Prioritization framework

| Priority | Work item | Rationale |
|---|---|---|
| P0 | Keep writes disabled and safety boundary explicit | Prevent unsafe reliance on prototype |
| P0 | Fix endpoint-change and response-validation gaps | Core acquisition correctness |
| P0 | Add quality and stale-data behavior | Prevent misleading process display |
| P1 | Unit and simulated integration tests | Reduce regression risk |
| P1 | Structured logs and recovery tests | Improve diagnosis and reliability |
| P1 | Authentication and RBAC | Required before multi-user operation |
| P1 | Backup/restore and retention | Protect historical records |
| P2 | Alarm lifecycle enhancements | Improve operational usability |
| P2 | Independent acquisition service | Improve lifecycle and scalability |
| P2 | Multi-device architecture | Expand deployment scope |
| P3 | Water-treatment analytics | Deliver process-specific value |
| P3 | Installer and release lifecycle | Support controlled product adoption |

## 6. Product acceptance metrics

Metrics must be agreed for each deployment. Examples include:
- Tag mapping and scaling accuracy at defined test points.
- Maximum permitted data age under normal operation.
- Communication recovery time after a defined network fault.
- Data completeness over an agreed soak period.
- Database restore success and recovery time.
- Alarm event correctness against an approved test matrix.
- Access-control test pass rate.
- Agreed maximum supported devices and poll rates.
- KPI calculation agreement against a trusted reference dataset.

Do not publish numerical performance claims until measured under a defined test method and approved by the responsible engineering owner.

## 7. Risks and dependencies

| Risk / dependency | Impact | Mitigation |
|---|---|---|
| Incorrect tag mapping or scaling | Misleading process information | Independent verification and signed mapping |
| HMI firmware/protocol differences | Communication failure | Compatibility matrix and bench test |
| Uncontrolled OT network access | Cybersecurity exposure | Segmentation and allow-listing |
| Weak user identity | Untraceable actions | Authentication and RBAC |
| Alarm nuisance or missed events | Operator distrust | Approved alarm philosophy and tests |
| Database loss or disk exhaustion | Loss of history | Retention, monitoring, backup and restore |
| KPI input quality | Incorrect analytics | Data-quality rules and validation |
| Scope expansion too early | Reliability and schedule risk | Complete single-device hardening first |

## 8. Governance and change control

Each release should include:
- Defined scope and owner.
- Requirements and acceptance criteria.
- Reviewed tag map and configuration.
- Version-controlled source and documentation.
- Automated test result.
- Commissioning and defect records.
- Security review and risk disposition.
- Release notes and rollback plan.
- Named operational support owner.

Changes to tag mapping, scaling, alarm limits, command semantics, or network configuration should be treated as controlled engineering changes.

## 9. Roadmap statement

This roadmap is a proposed engineering sequence, not a delivery commitment or a declaration of completed capability. Progress should be measured through verified functionality, test evidence, risk reduction, and operational acceptance.
