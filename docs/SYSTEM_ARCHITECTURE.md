# System Architecture — Industrial HMI Monitor

**Architecture status:** Current prototype with recommended target-state design  
**Reference device:** Delta DOP-107EV  
**Communication:** Modbus TCP  
**Scope:** Single-device monitoring prototype

## 1. Purpose

This document defines the logical architecture, component responsibilities, data flow, persistence model, command boundary, and evolution path of Industrial HMI Monitor.

The current application is a PC-hosted Streamlit prototype. It reads selected tags from a Delta DOP-107EV HMI over Modbus TCP, displays live values, stores samples and basic events in SQLite, and provides historical views. It includes an optional coil-write demonstration that is disabled by default.

The architecture does not position the application as a PLC, safety controller, deterministic control loop, or certified alarm annunciator.

## 2. Architectural principles

1. **Safety remains local:** PLC and designated safety systems retain all interlocks, permissives, trips, and emergency shutdowns.
2. **Monitoring first:** Read-only operation is the default commissioning and deployment mode.
3. **Explicit data quality:** Invalid, stale, and unavailable data must never be presented as fresh measurements.
4. **Traceability:** Tag mappings, configuration, events, and test evidence should be versioned and reviewable.
5. **Least privilege:** Network and user access should be restricted to the minimum necessary.
6. **Separation of concerns:** Acquisition, validation, persistence, alarm evaluation, and presentation should be separable as the product matures.
7. **No unsafe replay:** A pending command must not be replayed automatically after restart or communication recovery.

## 3. Current logical architecture

```text
+------------------------------------------+
| Delta DOP-107EV HMI / Modbus TCP server  |
+----------------------+-------------------+
                       |
                OT Ethernet network
                       |
                Approved TCP/502
                       |
+----------------------v-------------------+
| Python Modbus communication manager      |
| - TCP client                             |
| - read holding register                  |
| - read coil                              |
| - timeout / retry / reconnect            |
+----------------------+-------------------+
                       |
+----------------------v-------------------+
| Conversion and basic validation          |
| - raw register conversion                |
| - plausibility check                     |
| - communication status                   |
+----------------------+-------------------+
                       |
+----------------------v-------------------+
| Streamlit application services           |
| - live display                           |
| - threshold event handling               |
| - acknowledgement                        |
| - optional supervised command            |
+----------------------+-------------------+
                       |
+----------------------v-------------------+
| SQLite                                   |
| - samples                                |
| - alarms                                 |
| - audit                                  |
+----------------------+-------------------+
                       |
+----------------------v-------------------+
| Streamlit user interface                 |
| - live metrics                           |
| - trend                                  |
| - alarm history                          |
| - audit trail / CSV export               |
+------------------------------------------+
```

This diagram describes the current prototype at a logical level. It does not imply the existence of authentication, role-based access, independent background services, high availability, or hardened gateway controls.

## 4. Component responsibilities

### 4.1 Device and network interface

The HMI exposes selected Modbus data. The monitoring host connects over TCP port 502 on an approved OT network path. Network policy should allow only approved source hosts and destinations.

The prototype has one configured endpoint. A future device registry should store device identity, protocol, address, port, unit ID, timeout, poll interval, tag map, and configuration revision.

### 4.2 Modbus communication manager

The current manager serializes client operations with a lock and provides connection, read, write, timeout, and retry handling.

Required hardening:
- Detect changes to IP address and port and recreate the connection.
- Validate response type, error state, and returned item count.
- Maintain last-good timestamp and consecutive failure count.
- Distinguish TCP failure, timeout, Modbus exception, invalid payload, and conversion failure.
- Apply controlled reconnect backoff.
- Avoid overlapping polls and uncontrolled concurrent clients.
- Record diagnostic events without exposing credentials.

### 4.3 Data conversion and validation

The temperature reference conversion is:

`Engineering value = (Raw value / divisor) + offset`

The current divisor is 10 and offset is zero. This is a project-specific assumption. Production tag definitions should explicitly identify:
- Source device and protocol address.
- Function code and data type.
- Signedness and byte/word order.
- Scale and offset.
- Engineering unit.
- Valid operating and instrument ranges.
- Quality and stale-data rules.
- Mapping revision and approval owner.

### 4.4 Application services

Application services coordinate polling, persistence, threshold evaluation, alarm acknowledgement, CSV export, and optional command verification.

In the prototype, acquisition is triggered from a Streamlit fragment. This is convenient for a demonstration but couples polling lifecycle to the UI runtime. A production design should use an independent supervised acquisition worker and expose data to the UI through a controlled service interface.

### 4.5 Persistence

SQLite stores samples, alarm events, and audit records. A production implementation must define:
- Database schema version and migration strategy.
- Transaction boundaries and write contention behavior.
- Indexing and query performance.
- Retention, archive, and deletion policy.
- Backup and restore.
- Disk-full behavior.
- Integrity monitoring.
- Access controls and encryption requirements based on site policy.
- Export reconciliation and audit retention.

### 4.6 Presentation layer

Streamlit provides rapid development of a browser-based operator/engineering dashboard. Current views include live metrics, trends, alarm history, acknowledgement, and audit events.

Production requirements include authenticated sessions, role-based views and actions, session timeout, secure deployment, browser access controls, usability testing, and a supported release lifecycle.

## 5. Data flow

1. The acquisition function initiates a Modbus TCP connection or reuses an active connection.
2. The client reads the configured holding register and coil.
3. The application checks Modbus response errors and extracts the returned values.
4. The raw register is converted using the configured divisor.
5. A basic plausibility check is applied to the calculated temperature.
6. The result or communication failure is stored in SQLite.
7. A successful sample is evaluated against configured high and low thresholds.
8. The dashboard renders current status, trends, alarms, and audit information.
9. If the separately gated command function is used, the application writes the coil, reads it back, and records the result.

The current flow needs stronger response-length validation, explicit data-quality states, and independent acquisition scheduling before production use.

## 6. Data model

| Entity | Principal attributes | Purpose |
|---|---|---|
| Device | ID, name, endpoint, protocol, unit ID, enabled state, configuration revision | Device registry in future design |
| Tag | device ID, address, function, data type, scale, offset, unit, limits | Controlled tag mapping |
| Sample | timestamp, device, tag, raw value, engineering value, quality, response time | Process history |
| Alarm event | code, message, raised/cleared time, priority, state, acknowledgement | Event lifecycle |
| Audit event | actor identity, action, target, requested value, read-back, outcome, timestamp | Traceable operator action |
| System event | component, severity, event code, detail, timestamp | Diagnostics and health |

The current SQLite schema implements only a subset of this target model. Do not assume the future entities are already present in the database.

## 7. Data quality and stale-state model

A future release should use explicit quality values:

| Quality | Meaning | Display behavior |
|---|---|---|
| GOOD | Valid, current measurement | Display value and sample timestamp |
| COMM_LOSS | No communication with device | Mark unavailable; show last-good age |
| TIMEOUT | Request exceeded timeout | Mark unavailable and log timeout |
| BAD_RESPONSE | Invalid or incomplete Modbus response | Reject measurement |
| OUT_OF_RANGE | Value outside approved engineering range | Mark invalid; retain diagnostic context |
| STALE | Last valid value exceeds configured age | Clearly label stale; do not present as current |
| CONFIG_ERROR | Invalid tag or endpoint configuration | Disable affected acquisition |

A failed read must not be converted to zero or silently reused as a fresh measurement. Last-known values may be displayed only with an unmistakable stale indicator and age.

## 8. Alarm architecture

The current prototype creates basic active high/low threshold events and supports acknowledgement. A target alarm service should define:
- Alarm source and tag.
- Setpoint and deadband.
- On-delay and off-delay.
- Priority and operator response.
- Active, cleared, acknowledged, and returned-to-normal states.
- Shelving and suppression rules where appropriate.
- Alarm flood and chattering management.
- Event retention and audit requirements.

Alarm limits should be validated by the process owner. Dashboard alarm events must not be treated as substitutes for PLC protection or certified alarm functions.

## 9. Command architecture and safety boundary

The current command path is an optional single-coil write followed by read-back. It is disabled unless `ENABLE_WRITES=true`.

Before any command path is approved:
1. Confirm address, polarity, and semantics from the approved design.
2. Verify PLC-side permissives and interlocks.
3. Establish authenticated operator identity and role authorization.
4. Define command confirmation, timeout, retry, and duplicate behavior.
5. Confirm independent physical feedback for equipment response.
6. Test loss of communication during command and read-back.
7. Record the requested action and outcome.
8. Define an approved rollback and manual operating procedure.

A successful Modbus write or matching bit read-back does not prove a physical process outcome. Never automatically replay a command after restart or recovery.

## 10. Recommended target-state architecture

For a future multi-device product, consider the following separation:

```text
OT devices / HMI / PLC gateways
             |
       Segmented OT network
             |
  Device-specific acquisition workers
             |
  Protocol adapters and tag validation
             |
       Bounded message queues
             |
   Application / analytics services
      |          |          |
   Historian   Alarm      Audit
      |          |          |
      +------ Data services ------+
                     |
          Authenticated API layer
                     |
        Web dashboard / reporting
```

This is a recommendation, not the current implementation. Technology selection should follow scale, availability, support, and cybersecurity requirements rather than introducing infrastructure prematurely.

## 11. Availability and recovery

A production design should specify expected behavior for:
- HMI restart.
- Ethernet switch or network interruption.
- Host restart.
- Application crash.
- Database lock or disk full.
- Time-source loss or clock correction.
- Configuration change during operation.
- Application upgrade and rollback.
- Loss of a single device in a multi-device installation.

Use a restricted OS service account, supervised process lifecycle, controlled startup/shutdown, health checks, structured logs, and tested backup/restore. Never replay pending commands automatically.

## 12. Architecture decisions

| Decision | Current prototype | Revisit when |
|---|---|---|
| UI | Streamlit | Multi-role or enterprise UX required |
| Protocol | Modbus TCP | Additional protocols or gateways required |
| Storage | SQLite | Multi-device throughput or concurrent writers grow |
| Runtime | UI-coupled Python process | Always-on acquisition is required |
| Device count | One HMI | Multi-device management is required |
| Identity | Free-text operator label | Before any operational command or multi-user release |
| Command | Single coil, disabled by default | Only after formal safety/security approval |

## 13. Architecture acceptance criteria

The architecture should not be considered production-approved until:
- Tag mapping and conversion are independently verified.
- Data-quality and stale behavior are tested.
- Communication loss and recovery meet agreed criteria.
- Data persistence and restore are demonstrated.
- Alarm behavior is accepted by the process owner.
- User identity and access controls are tested.
- Network segmentation and cybersecurity review are complete.
- Performance and soak tests meet documented targets.
- FAT/SAT and operational ownership are signed off.
