# Technical Report — Industrial HMI Monitor

**Document class:** Engineering prototype technical report  
**Product:** Industrial HMI Monitor  
**Reference device:** Delta DOP-107EV  
**Communication:** Modbus TCP  
**Implementation:** Python, Streamlit, Pymodbus, Pandas, SQLite  
**Status:** Prototype; site validation and production hardening pending

## 1. Executive summary

Industrial HMI Monitor is a PC-hosted prototype for monitoring selected data exposed by a Delta DOP-107EV HMI over Modbus TCP. The current application reads one holding register used for temperature and one coil used for mode indication. It displays live values and communication state, stores samples and events in SQLite, provides basic high/low threshold event handling and acknowledgement, and exports selected history as CSV.

The application also contains an optional supervised coil-write path. Writes are disabled by default and require the environment variable `ENABLE_WRITES=true`. The mode coil polarity is not verified. The application is not a certified SCADA package, safety system, or replacement for PLC control and protection.

## 2. Project objectives

### 2.1 Prototype objectives
- Demonstrate PC-to-HMI Modbus TCP communication.
- Display selected process values and status.
- Preserve timestamped local sample history.
- Provide basic alarm event recording and acknowledgement.
- Provide an auditable record of optional operator coil requests.
- Establish a maintainable baseline for future product development.

### 2.2 Non-objectives
The current version does not provide certified alarm management, safety control, deterministic closed-loop control, enterprise identity integration, multi-site device management, high availability, or a production cybersecurity assurance case.

## 3. Reference installation and mapping

| Parameter | Reference value | Status |
|---|---|---|
| HMI model | Delta DOP-107EV | User-provided project configuration |
| HMI IP | `192.168.10.222` | Reference address; site dependent |
| TCP port | `502` | Modbus TCP |
| Unit ID | `1` | Confirm on target |
| Temperature reference | 40001 | Displayed Modbus reference |
| Temperature offset | `0` | Python protocol offset |
| Temperature type | Unsigned 16-bit word | DIAScreen numeric display configuration |
| Temperature divisor | `10` | Inferred; validate at multiple points |
| Mode coil reference | 02049 | Displayed Modbus reference |
| Mode coil offset | `2048` | Python protocol offset |
| Coil ON meaning | AUTO | Assumption; unverified |
| Coil OFF meaning | MANUAL | Assumption; unverified |

Modbus reference addresses are often shown as one-based values while client libraries use zero-based protocol offsets. The address relationship must be verified with an independent Modbus client and the approved HMI/PLC mapping.

The DIAScreen temperature object reference was recorded as `{EtherLink1}1@R-0`, Word (16-bit), unsigned decimal, one fractional digit, gain 1.0 and offset 0.0. The application conversion `temperature = raw / 10.0` is an inference from the displayed decimal precision, not a confirmed device scaling specification. Validate it using several actual or safely simulated values.

## 4. Functional description

### 4.1 Modbus acquisition
The application instantiates a Modbus TCP client and reads:
- One holding register at the configured temperature offset.
- One coil at the configured mode offset.

The application uses a configurable socket timeout and bounded application-level retry count. A successful response is converted to a temperature value and checked against a broad plausibility range. Failed reads return an unavailable state rather than a new process value.

### 4.2 User interface
The Streamlit interface includes:
- Device connection and mapping fields.
- Temperature, raw register, mode coil and response-time indicators.
- Communication health message and counters.
- Configurable high and low alarm thresholds.
- Optional AUTO/MANUAL request controls.
- Temperature trend view.
- Alarm history and acknowledgement controls.
- Operator audit history and CSV export.

### 4.3 Alarm event behavior
The current application creates a high or low alarm event when the valid temperature crosses the configured threshold and closes the active event when the condition clears. It avoids creating a second active event with the same alarm code while one remains active. Acknowledgement stores the operator name and timestamp.

This is basic event handling, not a complete industrial alarm philosophy. It does not yet implement configurable deadband, on/off delays, priority rationalization, shelving, suppression by operating state, alarm flood management, or a fully defined lifecycle.

### 4.4 Command behavior
The command feature is disabled by default. When enabled, the application writes the selected coil value, reads the coil back, compares the returned bit with the requested value, and records the result in the audit table.

Read-back confirms only the bit value returned by the Modbus server. It does not prove that a pump, valve, blower, or process entered the requested physical state. Confirm actual coil semantics and PLC permissives before any write test. Never use the dashboard to bypass PLC interlocks.

## 5. Software architecture

| Layer | Current implementation | Responsibility |
|---|---|---|
| Presentation | Streamlit | Operator display, trend, alarms, audit |
| Protocol | Pymodbus ModbusTcpClient | Modbus TCP read/write |
| Application | Python functions and ModbusManager | Polling, validation, alarm/event coordination |
| Persistence | SQLite | Samples, alarm events, audit records |
| Data handling | Pandas | Query and tabular export |
| Export | Streamlit download controls | CSV export |

The current application is a single-device prototype. A future multi-device product should separate acquisition workers from UI sessions, use a device registry, apply bounded queues, and supervise each connection independently.

## 6. Data persistence

The SQLite database uses three principal tables:

### 6.1 samples
Stores timestamp, device IP, temperature, raw register, mode coil, communication status, response time, and diagnostic message.

### 6.2 alarms
Stores timestamp, alarm code, message, active state, acknowledgement state, acknowledging operator, and acknowledgement timestamp.

### 6.3 audit
Stores timestamp, operator, action, requested value, read-back value, result, and details.

SQLite WAL mode is enabled. A production release still needs a defined retention policy, scheduled backup, tested restore, schema migration, disk-full handling, database integrity checks, access controls, and clock synchronization. SQLite records should not be represented as tamper-proof audit evidence without additional controls.

## 7. Installation and operation

### 7.1 Prerequisites
- Supported Windows PC or validated Python host.
- Python version compatible with the tested dependency set.
- Network connectivity to the HMI on TCP port 502.
- Modbus TCP server enabled and mapping configured in the HMI/PLC project.

### 7.2 Installation
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 7.3 Start application
```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501` on the host PC. Use the virtual environment for repeatable package installation.

### 7.4 Environment configuration
| Variable | Default | Purpose |
|---|---:|---|
| `HMI_IP` | `192.168.10.222` | HMI address |
| `HMI_PORT` | `502` | TCP port |
| `HMI_UNIT_ID` | `1` | Unit/device ID |
| `TEMP_REGISTER` | `0` | Holding-register offset |
| `MODE_COIL_ADDRESS` | `2048` | Coil offset |
| `TEMP_DIVISOR` | `10` | Engineering conversion divisor |
| `POLL_SECONDS` | `2` | Poll interval |
| `MODBUS_TIMEOUT` | `2` | Socket timeout |
| `MODBUS_RETRIES` | `2` | Application-level retry count |
| `HMI_DB_PATH` | Documents/Delta_HMI_Logs/industrial_hmi.db | SQLite path |
| `ENABLE_WRITES` | `false` | Supervisory write enable |

## 8. Commissioning procedure

1. Keep writes disabled.
2. Verify HMI IP, TCP port, Unit ID and network route.
3. Read register 40001 with an independent Modbus client.
4. Compare raw values between the independent client and dashboard.
5. Validate temperature scaling against multiple known readings.
6. Read coil 02049 and verify indication against PLC/HMI status.
7. Confirm sample persistence and CSV export.
8. Test network interruption and restoration under an approved procedure.
9. Test alarm behavior with a safe simulated value.
10. Review database restart persistence and backup.
11. Only after separate approval, validate command semantics and write/read-back behavior on a safe test setup.

## 9. Verification test matrix

| ID | Test | Expected result | Evidence |
|---|---|---|---|
| VT-01 | Holding-register read | Dashboard raw value agrees with independent client | Raw-value record |
| VT-02 | Temperature scaling | Engineering value agrees at multiple points | Mapping sheet |
| VT-03 | Coil read | Display agrees with verified PLC/HMI status | Screenshot |
| VT-04 | Network disconnect | Communication fault shown; no fresh value implied | Log |
| VT-05 | Network recovery | Polling resumes automatically | Recovery timestamps |
| VT-06 | Invalid address/exception | Invalid response rejected and diagnosed | Log |
| VT-07 | High threshold | High alarm event created | Alarm record |
| VT-08 | Low threshold | Low alarm event created | Alarm record |
| VT-09 | Alarm acknowledgement | Operator and time stored | Database record |
| VT-10 | Write disabled | Command controls unavailable | Screenshot |
| VT-11 | Approved command | Coil read-back compared with request | Audit record |
| VT-12 | App restart | Committed history retained | DB inspection |
| VT-13 | Soak test | No unexplained crash/resource growth | Soak report |
| VT-14 | Power interruption | Recovery follows approved procedure | Recovery report |
| VT-15 | Unauthorized access | Access denied in secured release | Security evidence |
| VT-16 | Disk full | Controlled failure; no silent corruption | Test log |
| VT-17 | Time synchronization | Timestamps consistent | Time comparison |
| VT-18 | CSV export | Export reconciles with stored records | Reconciliation |

No test should be marked passed until executed and supported by evidence. The repository build process has not performed hardware FAT/SAT or production acceptance testing.

## 10. Reliability and production gaps

Priority engineering work:
- Add explicit data-quality states and stale-value age.
- Validate configuration inputs and register ranges.
- Add structured rotating logs and diagnostic export.
- Add unit tests and simulated Modbus integration tests.
- Test malformed responses, timeouts, network loss, server restart and recovery.
- Define alarm deadband, delay, priority and lifecycle.
- Add authentication, authorization and session management.
- Add service supervision, controlled shutdown and restart behavior.
- Add database retention, backup, restore and disk-full tests.
- Add multi-device connection isolation and load tests.
- Pin tested dependencies and introduce CI.
- Add signed packaging, release versioning and rollback.
- Complete cybersecurity assessment and FAT/SAT.

## 11. Cybersecurity and safety

- Do not expose Modbus TCP port 502 directly to the public internet.
- Restrict TCP/502 to approved hosts in segmented OT networks.
- Use an approved VPN or secure remote-access gateway.
- Protect the host, database, logs and backups.
- Use named accounts and least privilege in a production version.
- Keep safety interlocks, permissives, trips and emergency shutdowns in the PLC or designated safety system.
- Treat command functionality as a separate risk-assessed feature.

## 12. Commercialization strategy

Recommended initial positioning: **Water Treatment Plant Monitoring and Analytics**. A process-specific product can provide value through:
- SWRO feed, permeate and reject flow monitoring.
- Pressure, conductivity and temperature trending.
- Recovery and salt-rejection calculations.
- High-pressure pump energy and efficiency indicators.
- Aeration blower energy and runtime.
- DO/NH4 monitoring and operational performance indicators.
- Alarm frequency and equipment runtime analytics.

All KPIs must have defined formulas, engineering units, validated instrument inputs, and comparison against trusted plant reference data before being marketed as validated.

Recommended release gates:
1. Test-bench demonstration.
2. Verified tag mapping and scaling.
3. FAT with recorded evidence.
4. Monitoring-only pilot.
5. Reliability and cybersecurity review.
6. Separate command-path validation if required.
7. SAT and customer acceptance.
8. Installer, operator manual, maintenance procedure, support model, and rollback plan.

## 13. Conclusion

The repository establishes a useful proof-of-concept baseline for Modbus monitoring, local history, basic alarm events, acknowledgement, and optional coil write/read-back. It should be treated as an engineering prototype. Production deployment requires actual HMI/PLC validation, reliability testing, cybersecurity controls, alarm philosophy, user management, packaging, and formal customer acceptance.
