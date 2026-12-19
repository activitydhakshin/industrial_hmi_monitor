# Technical Report — Industrial HMI Monitor

**Document type:** Engineering technical report  
**Project:** Industrial HMI Monitor  
**Reference equipment:** Delta DOP-107EV HMI  
**Protocol:** Modbus TCP  
**Software stack:** Python, Streamlit, Pymodbus, Pandas, SQLite  
**Document status:** Prototype design and implementation description  
**Release status:** Not production-approved

## 1. Executive summary

Industrial HMI Monitor is a PC-hosted engineering prototype that acquires selected data exposed by a Delta DOP-107EV HMI over Modbus TCP. The current implementation reads one holding register used as a temperature value and one coil used as a mode indication. It presents live values and communication status through a Streamlit interface, records timestamped samples and basic alarm events in SQLite, provides historical trend review and CSV export, and includes an optional supervised coil-write demonstration.

The application is designed to demonstrate an end-to-end industrial data path: field/HMI data exposure, Ethernet communication, protocol acquisition, engineering conversion, visualization, local persistence, and operator event recording.

The current software is a single-device prototype. It is not a certified SCADA product, safety controller, deterministic control system, or validated process optimization platform. The optional command path is disabled by default. The command coil semantics and polarity remain assumptions until verified against the approved PLC/HMI design and physical feedback.

## 2. Background and engineering motivation

Industrial facilities require accessible process visibility, historical context, and traceable operational events. Small pilot systems and test rigs may expose useful data through an HMI but lack a dedicated engineering dashboard for rapid experimentation and analysis.

This prototype explores a lightweight software layer that can consume selected Modbus TCP data without replacing the existing PLC/HMI control architecture. It provides a foundation for later engineering applications such as equipment monitoring, energy analysis, process KPI calculation, and multi-device data aggregation.

## 3. Objectives

### 3.1 Functional objectives

- Establish a Modbus TCP client connection to the reference HMI.
- Read a configured holding register and coil.
- Convert the raw temperature register to an engineering value using a configurable divisor.
- Display live process and communication information.
- Store valid and failed acquisition attempts with timestamps.
- Generate basic high- and low-threshold alarm events.
- Support alarm acknowledgement and event review.
- Export selected historical records in CSV format.
- Record optional command requests and their read-back result.

### 3.2 Quality objectives

- Keep writes disabled by default.
- Provide bounded communication timeout and retry behavior.
- Make communication failure visible.
- Preserve historical records locally.
- Document tag assumptions and commissioning steps.
- Maintain clear separation between supervisory monitoring and PLC safety/control responsibilities.

### 3.3 Explicit non-objectives

The current release does not implement certified alarm management, closed-loop process control, safety functions, enterprise user identity, role-based access control, high availability, multi-site management, validated cybersecurity controls, or a production support lifecycle.

## 4. System boundary and reference installation

| Item | Reference |
|---|---|
| HMI model | Delta DOP-107EV |
| Protocol | Modbus TCP |
| HMI IP | `192.168.10.222` |
| TCP port | `502` |
| Unit ID | `1` |
| Temperature tag | Holding register protocol offset `0` |
| Mode indication | Coil protocol offset `2048` |
| Temperature divisor | `10` |
| Poll interval | `2 s` default |
| Write permission | Disabled by default |

The IP address is a private-network reference and must be confirmed at the installation. Do not assume it is suitable for another network or customer environment.

### 4.1 Register addressing

The temperature is commonly referred to as holding register 40001, while the Python protocol offset is configured as zero. Modbus device documentation, HMIs, and client libraries can use different reference conventions. Confirm the actual protocol offset with the HMI project and an independent Modbus client.

### 4.2 Temperature engineering conversion

The prototype uses:

`Temperature (°C) = Raw register / 10`

This conversion is inferred from a DIAScreen numeric-display configuration described as a 16-bit unsigned Word with one fractional digit. It is not a universally valid Delta scaling rule. Verify at multiple known values, including safe simulated test values where possible. Record raw value, HMI displayed value, calculated value, time, and project revision.

### 4.3 Mode indication and command assumption

The current reference mapping uses coil offset 2048, often displayed as 02049 under one-based notation. ON=AUTO and OFF=MANUAL is an unverified project assumption. Read-only indication must be checked against the PLC/HMI design and actual operating state before any command path is considered.

## 5. Functional description

### 5.1 Modbus acquisition

The application uses Pymodbus TCP client operations to read:
- One holding register for the raw temperature.
- One coil for the mode bit.

The communication manager serializes access using a re-entrant lock, applies configured timeouts and bounded retry attempts, and closes a failed client before a subsequent connection attempt.

The current implementation should be further hardened to detect endpoint configuration changes, validate response type and payload length explicitly, and distinguish communication faults from invalid or out-of-range data.

### 5.2 Engineering conversion and validation

A raw unsigned register is converted using the configured divisor. The code applies a broad plausibility range to the resulting temperature. This is a basic guard only; it is not a process-specific validation range.

A production design should define tag metadata including data type, engineering unit, scaling, offset, valid range, quality rules, source address, and versioned mapping approval.

### 5.3 Visualization

The Streamlit interface provides:
- Device connection configuration.
- Temperature and raw register metrics.
- Mode coil state.
- Communication response time.
- Communication health message.
- Configurable high/low alarm thresholds.
- Supervised command controls when explicitly enabled.
- Historical temperature trend.
- Alarm event table and acknowledgement.
- Operator audit table and CSV export.

The current free-text operator name is an audit label only. It must not be treated as authenticated identity.

### 5.4 Persistence

SQLite stores three logical record types:

| Table | Key fields | Purpose |
|---|---|---|
| `samples` | timestamp, device IP, temperature, raw value, mode, communication state, response time, message | Acquisition history |
| `alarms` | timestamp, alarm code, message, active, acknowledged, operator, acknowledgement time | Basic alarm events |
| `audit` | timestamp, operator label, action, requested value, read-back, result, details | Command and acknowledgement events |

The present database schema is a prototype. Production use requires schema migration, retention, backup, restore, integrity monitoring, disk-full handling, access controls, and defined transaction behavior.

### 5.5 Alarm handling

The application evaluates high and low threshold conditions during successful acquisition. It creates an active event if one does not already exist for the alarm code and closes the active event when the condition clears. Alarm acknowledgement is stored separately.

This is basic event tracking, not a complete industrial alarm-management implementation. Deadband, on/off delay, priority, shelving, suppression, rationalization, alarm flood handling, and approved alarm philosophy are not implemented.

### 5.6 Optional command path

When explicitly enabled by environment configuration, the UI can request AUTO or MANUAL by writing the configured coil and then reading it back. A matching bit is recorded as a successful write/read-back.

This does not prove physical equipment response or process outcome. The current application lacks authenticated operator identity and production-grade role/approval enforcement. Do not enable writes on a live process until the mapping, command semantics, PLC permissives, physical feedback, risk assessment, authorization, and operating procedure are approved and tested.

## 6. Software architecture

The prototype is organized around:
1. Configuration values from environment defaults and UI inputs.
2. A cached Modbus manager that serializes protocol operations.
3. Acquisition and conversion logic.
4. SQLite persistence functions.
5. Alarm and audit helper functions.
6. Streamlit presentation and user interaction.

The UI fragment triggers periodic acquisition. For a production always-on service, acquisition should be decoupled from browser sessions and UI reruns. A managed background worker, bounded queues, health supervision, and independent persistence service would provide a more robust foundation.

## 7. Reliability considerations

Current measures include timeouts, bounded retries, exception handling, client closure after failed operations, and visible communication status.

Further work is required for:
- Endpoint change detection and connection reinitialization.
- Explicit Modbus response type and length validation.
- Backoff policy and reconnect diagnostics.
- Last-good sample age and explicit quality state.
- Database lock and disk-full behavior.
- HMI restart and network restoration tests.
- Host restart and service supervision.
- Long-duration resource and stability testing.
- Prevention of overlapping polling across users/sessions.
- Consistent handling of timestamps and clock synchronization.

## 8. Cybersecurity and safety

The application must operate only on approved OT network paths. TCP/502 must not be exposed to the public internet. Use segmentation, host allow-lists, controlled remote access, least privilege, secure backup handling, and protected operator access.

Safety interlocks, permissives, trips, and emergency shutdowns must remain within the PLC or designated safety system. The dashboard must never become the sole means of protection or be used to bypass an interlock.

## 9. Verification strategy

The commissioning plan defines read-only mapping checks, data conversion checks, alarm and persistence tests, communication-loss recovery, and a separately approved command-path phase.

Evidence should include:
- HMI/PLC project revision and device firmware.
- Approved tag mapping sheet.
- Independent Modbus client readings.
- Raw-to-engineering comparison at multiple values.
- Timestamped screenshots and logs.
- Test execution record with PASS/FAIL/NOT RUN.
- Defect and corrective action references.
- Reviewer and process-owner sign-off.

A test plan is not evidence of test completion. No test should be represented as passed until it has been executed and its evidence reviewed.

## 10. Current limitations and risk register

| ID | Limitation / risk | Potential consequence | Recommended action |
|---|---|---|---|
| R-01 | Endpoint changes may reuse an old connected client | Wrong endpoint / misleading communication status | Reconnect on endpoint configuration change |
| R-02 | Response payload length not explicitly validated | Invalid response handling or runtime exception | Validate response type and item count |
| R-03 | Free-text operator identity | Weak accountability and spoofable audit label | Implement authenticated identity and RBAC |
| R-04 | No explicit stale-age state | Operator may misinterpret old data | Add quality state and sample age |
| R-05 | Basic threshold alarm logic | Chattering or nuisance alarms | Add deadband, delay, priority, lifecycle |
| R-06 | Single UI-driven acquisition loop | Session-dependent operation and scaling limits | Separate acquisition worker from UI |
| R-07 | Limited automated tests | Regressions may go undetected | Add unit and simulated integration tests |
| R-08 | Local SQLite without operational policy | Data loss or storage exhaustion | Retention, backup, restore and capacity tests |
| R-09 | Optional write path without RBAC | Unauthorized command request | Keep disabled; implement security and approval controls |
| R-10 | No physical feedback verification | Bit state may be mistaken for equipment success | Add independent process feedback and PLC validation |

## 11. Development and release strategy

Recommended release gates:

1. **Engineering baseline:** code review, mapping review, test environment definition.
2. **Read-only bench verification:** address, scaling, data quality, response and recovery.
3. **Software reliability:** unit tests, simulated Modbus tests, database tests, soak test.
4. **Cybersecurity review:** network segmentation, host hardening, identity, permissions, backup.
5. **Monitoring pilot:** approved site, read-only mode, operator feedback and documented support.
6. **Command-path review:** separate risk assessment, PLC-side permissives, identity and physical feedback.
7. **FAT/SAT:** objective acceptance criteria, signed evidence and defect closure.
8. **Controlled release:** versioning, installer, manual, backup/restore, rollback and support plan.

## 12. Future water-treatment applications

Potential future scope includes SWRO pressure/flow/conductivity monitoring, recovery and salt-rejection calculations, high-pressure pump specific energy, blower energy and runtime, DO/NH4 monitoring, and ABAC performance indicators.

Each KPI must have a controlled definition, formula, units, source tag list, data-quality rules, validation data, and process-owner sign-off. Do not label a calculated indicator as validated until it has been compared with trusted reference data and accepted.

## 13. Conclusion

The project demonstrates a useful proof-of-concept path from a Delta HMI Modbus TCP interface to a browser dashboard and local data store. Its value is in establishing a documented and extensible engineering baseline. It remains a prototype until the identified software, reliability, cybersecurity, process-validation, and acceptance activities have been completed.
