# Product Roadmap — Industrial HMI Monitor

## Product direction

Evolve the current Delta HMI monitoring prototype into a configurable industrial monitoring platform, with an initial vertical focus on water and wastewater treatment. The differentiator should be process-specific monitoring, traceable operational data, actionable alarms, and validated energy/performance analytics—not simply a generic Modbus screen.

## Phase 0 — Prototype baseline

**Objective:** Demonstrate read-only acquisition and basic visualization.

Current repository scope:
- One Delta DOP-107EV reference endpoint.
- One temperature register and one mode coil.
- Streamlit presentation.
- SQLite sample/event/audit persistence.
- Basic threshold event handling and CSV export.
- Optional command path disabled by default.

**Exit evidence:** Repeatable demonstration, validated mapping sheet, source-controlled release, and known limitations documented.

## Phase 1 — Engineering hardening

**Priority:** Highest.

Deliver:
- Explicit data-quality and stale-data states.
- Structured rotating logs and diagnostic bundle.
- Unit tests for conversion, alarms, persistence, and failure handling.
- Simulated Modbus integration tests.
- Network-loss, delayed-response, malformed-response, and restart tests.
- Database backup/restore and disk-full behavior.
- Configuration validation and versioned configuration.
- Pinned, tested dependency set.
- CI workflow for linting, tests, and packaging.

**Exit gate:** Test evidence and defect closure. No claim of production readiness without measured results.

## Phase 2 — Security and operational readiness

Deliver:
- Authentication and role-based authorization.
- Separate viewer, operator, and administrator permissions.
- Session timeout and protected configuration.
- OS service deployment and supervised restart.
- Audit integrity and retention policy.
- Secure update and rollback process.
- OT network deployment guide and threat review.

**Exit gate:** Security assessment, backup/restore proof, operational support process, and approved deployment architecture.

## Phase 3 — Multi-device platform

Deliver:
- Device registry and reusable protocol drivers.
- Per-device health and polling configuration.
- Site/plant/area/asset hierarchy.
- Bounded acquisition queues and database indexes.
- Multi-user concurrency tests.
- Centralized diagnostics and fleet-level health view.

**Exit gate:** Performance and resilience tests at an agreed device count and polling rate.

## Phase 4 — Water-treatment analytics

Potential process templates:
- SWRO feed, permeate, and reject flow.
- Feed and discharge pressure.
- Conductivity and temperature.
- Recovery and salt rejection calculations.
- High-pressure pump and energy consumption KPIs.
- Aeration blower runtime and energy.
- DO and NH4 monitoring for aeration control performance.
- Equipment runtime, alarm frequency, and maintenance indicators.

All calculations require documented engineering definitions, validated instrument inputs, unit handling, and comparison with trusted plant references before being marketed as validated analytics.

## Phase 5 — Commercial release

Deliver:
- Signed installer and versioned release package.
- Customer configuration and commissioning wizard.
- Operator, administrator, and maintenance manuals.
- FAT/SAT templates and acceptance evidence.
- Support, warranty, update, and vulnerability disclosure process.
- Licensing and customer data ownership terms.
- Product security and lifecycle policy.

## Product KPIs

| KPI | Measurement |
|---|---|
| Data availability | Valid sample time / scheduled sample time |
| Communication recovery | Time from link restoration to valid polling |
| Data integrity | Reconciled records / expected records |
| Alarm quality | Correct alarm events / approved test cases |
| Command integrity | Verified command outcomes / approved command tests |
| Supportability | Time to collect diagnostic evidence |
| Deployment repeatability | Successful installs / controlled install attempts |

## Commercial positioning

Start with a monitoring-only pilot for a defined process area. Avoid claiming universal PLC compatibility, certified alarm functionality, or production-grade cybersecurity until those capabilities have been implemented and independently verified. Offer a scoped pilot with agreed tags, KPIs, network boundaries, acceptance tests, and support ownership.
