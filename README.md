# Industrial HMI Monitor

**A Python-based industrial monitoring and process-visibility prototype for Delta HMI systems**

[![Python quality checks](https://github.com/activitydhakshin/industrial_hmi_monitor/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/activitydhakshin/industrial_hmi_monitor/actions/workflows/ci.yml)

Industrial HMI Monitor demonstrates how selected data exposed by a Delta DOP-107EV HMI can be acquired over Modbus TCP, validated, displayed in a browser-based dashboard, and stored locally for historical review. The prototype combines industrial communication, process visualization, basic threshold-event handling, local persistence, CSV export, and a separately gated supervisory command demonstration.

> [!IMPORTANT]
> **Engineering prototype — not approved for production control.** This repository is not a certified SCADA package, safety instrumented system, PLC, or deterministic control platform. It has not been demonstrated here to have passed formal FAT, SAT, cybersecurity assessment, or production acceptance. All safety functions, permissives, interlocks, trips, and emergency shutdowns must remain in the PLC or designated safety system. Writes remain disabled by default.

## 1. Project at a glance

| Attribute | Description |
|---|---|
| Project | Industrial HMI Monitor |
| Reference HMI | Delta DOP-107EV |
| Communication | Modbus TCP |
| Application | Python and Streamlit |
| Data processing | Pandas |
| Local persistence | SQLite |
| Protocol library | Pymodbus |
| Intended initial use | Read-only monitoring and engineering demonstration |
| Deployment scope | Single HMI / single monitoring host prototype |
| Maturity | Proof of concept; validation and hardening required |

### Project objectives

1. Demonstrate reliable PC-to-HMI Modbus TCP acquisition for selected tags.
2. Present process values and communication health in a clear operator-oriented interface.
3. Store timestamped samples and basic alarm events for later review.
4. Provide basic historical trends and CSV export.
5. Maintain an auditable record of optional supervisory requests.
6. Establish a documented foundation for future multi-device and water-treatment analytics.

### Out of scope

The current implementation does not provide closed-loop process control, deterministic control timing, certified alarm management, enterprise identity management, multi-site orchestration, high availability, validated process optimization, or a production cybersecurity assurance case.

## 2. Reference installation and tag mapping

| Parameter | Reference setting | Engineering status |
|---|---:|---|
| HMI | Delta DOP-107EV | Reference hardware |
| HMI address | `192.168.10.222` | Private OT-network reference; confirm locally |
| TCP port | `502` | Modbus TCP |
| Unit / device ID | `1` | Confirm server configuration |
| Temperature register | Holding-register offset `0` | Commonly displayed as 40001; verify addressing convention |
| Temperature conversion | `raw / 10` | Inferred; validate at multiple known values |
| Mode coil | Coil offset `2048` | Commonly displayed as 02049; verify addressing convention |
| Mode interpretation | ON=AUTO / OFF=MANUAL | **Unverified assumption** |
| Write enable | `false` | Default and recommended commissioning state |

Modbus reference notation can be one-based while protocol libraries generally use zero-based offsets. Confirm the address against the approved HMI/PLC project and an independent Modbus client. Do not infer the address from a display label alone.

The temperature conversion is based on the referenced DIAScreen numeric display configuration (16-bit unsigned Word with one fractional digit). Validate it against several known process values and record the HMI project revision, raw values, displayed values, and date. Do not apply 32-bit floating-point word ordering unless the actual tag definition requires it.

## 3. Current capabilities

- Reads one holding register and one coil using Modbus TCP.
- Configurable endpoint, unit ID, register/coil offsets, and scaling divisor.
- Displays temperature, raw register, mode bit, response time, and communication status.
- Stores successful and failed polling records in SQLite.
- Records basic high- and low-temperature threshold events.
- Supports manual alarm acknowledgement with an entered operator label.
- Displays historical temperature trends.
- Exports selected temperature history and audit records as CSV.
- Includes an optional coil-write path with read-back comparison.
- Keeps command controls disabled unless `ENABLE_WRITES=true` is explicitly configured.

**Important limitation:** the current operator-name field is not authentication. A coil read-back confirms the bit returned by the HMI/Modbus server; it does not prove that a motor, pump, valve, blower, or process reached the intended physical state.

## 4. Demonstration references

The repository includes the supplied HMI/Modbus evidence and dashboard demonstration:

- [Delta HMI Dashboard — PDF demonstration](https://github.com/user-attachments/files/36584646/Delta.HMI.Dashboard.pdf)
- ModScan temperature reading:

<img width="1232" height="424" alt="ModScan temperature register reading" src="https://github.com/user-attachments/assets/9edec26a-cb05-4c27-8b4d-084860ddca70" />

- Modbus communication reference:

<img width="687" height="374" alt="Modbus communication configuration" src="https://github.com/user-attachments/assets/568d8148-27b0-4ce8-99f5-d050a00fa3c8" />

- ModScan register reference:

<img width="1323" height="694" alt="ModScan register view" src="https://github.com/user-attachments/assets/6eabfb25-aafe-476b-8bd3-132bd064c6ec" />

- Additional HMI / project reference:

<img width="524" height="443" alt="HMI project reference" src="https://github.com/user-attachments/assets/c27bcc08-525f-4e64-88c1-429820e1b05b" />

See [HMI Screenshot Reference](docs/HMI_SCREENSHOT_REFERENCE.md) for written interpretation and configuration caveats. Screenshots are supporting evidence, not proof of completed FAT/SAT or production validation. Redact passwords, keys, customer identifiers, and sensitive network information from all future evidence.

## 5. System overview

```text
Delta DOP-107EV HMI / Modbus TCP server
                 |
          Segmented OT network
                 |
          Approved TCP/502 path
                 |
       Python Modbus communication
                 |
       Response and range validation
                 |
       Application services
       |          |          |
    Live UI   Alarm events  Audit records
       |          |          |
       +------- SQLite -------+
                 |
       Streamlit dashboard
                 |
       Authorized local access
```

This is a logical overview of the prototype. Authentication, role-based access, hardened network gateways, and a managed always-on acquisition service are not yet implemented.

## 6. Technology stack

| Layer | Technology | Responsibility |
|---|---|---|
| User interface | Streamlit | Live values, trends, alarms, audit display |
| Protocol | Pymodbus | Modbus TCP client operations |
| Data handling | Pandas | Historical data query and CSV export |
| Persistence | SQLite | Samples, alarm events, audit records |
| Runtime | Python | Application and integration logic |
| CI | GitHub Actions | Syntax and dependency import checks |

## 7. Installation and quick start

### Prerequisites

- Windows 10/11 or another supported Python host.
- Python version compatible with the installed Streamlit, Pandas, and Pymodbus releases.
- Network access from the monitoring host to the approved HMI endpoint on TCP port 502.
- Permission to install Python packages and create the local database directory.

### Windows PowerShell

```powershell
git clone https://github.com/activitydhakshin/industrial_hmi_monitor.git
cd industrial_hmi_monitor

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python -m streamlit run app.py
```

Open the local Streamlit address shown in the terminal, normally `http://localhost:8501`. Prefer `python -m streamlit` so the command uses the active Python environment.

### First-run checklist

1. Confirm the HMI endpoint and approved network route.
2. Start in monitoring-only mode.
3. Confirm raw register values against ModScan or another independent client.
4. Validate engineering scaling at multiple known values.
5. Confirm coil indication against the actual HMI/PLC state.
6. Check database creation and historical records.
7. Test network-loss indication and recovery.
8. Do not enable command writes during initial commissioning.

## 8. Configuration reference

Environment variables provide application defaults. The sidebar also exposes runtime communication fields.

| Variable | Default | Description |
|---|---:|---|
| `HMI_IP` | `192.168.10.222` | HMI IPv4 address |
| `HMI_PORT` | `502` | Modbus TCP port |
| `HMI_UNIT_ID` | `1` | Unit/device identifier |
| `TEMP_REGISTER` | `0` | Holding-register protocol offset |
| `MODE_COIL_ADDRESS` | `2048` | Coil protocol offset |
| `TEMP_DIVISOR` | `10` | Engineering conversion divisor |
| `POLL_SECONDS` | `2` | Poll interval in seconds |
| `MODBUS_TIMEOUT` | `2` | Socket timeout in seconds |
| `MODBUS_RETRIES` | `2` | Application-level read attempts |
| `HMI_DB_PATH` | `~/Documents/Delta_HMI_Logs/industrial_hmi.db` | SQLite database path |
| `ENABLE_WRITES` | `false` | Enables optional command controls when true |

For an approved test only, the environment variable can be set before starting the app. This is not a recommendation to enable writes in a live plant:

```powershell
$env:ENABLE_WRITES="true"
python -m streamlit run app.py
```

Do not place secrets in source code, README files, screenshots, command history, or public issue reports.

## 9. Data storage and operational care

The application uses a local SQLite database containing sample, alarm, and audit tables. Before any operational deployment, define and test:

- Database location and access permissions.
- Retention and archival policy.
- Backup frequency and off-host backup destination.
- Restore procedure and recovery-point objective.
- Disk-capacity monitoring and disk-full behavior.
- Time synchronization and timezone display.
- Database integrity checks and schema migration.
- Protection of process records and operator-action history.

SQLite is suitable for a compact local prototype. It is not automatically a tamper-proof audit repository or a substitute for a managed historian in a larger multi-user deployment.

## 10. Safety, cybersecurity, and operational boundaries

- Never expose Modbus TCP port 502 directly to the public internet.
- Segment the OT network and allow TCP/502 only from approved monitoring hosts.
- Use an approved VPN or secure remote-access gateway; do not use consumer port forwarding.
- Restrict host, database, log, and backup access.
- Use named authenticated accounts and least privilege in a production version.
- Keep all safety interlocks, permissives, trips, and emergency shutdowns in the PLC or designated safety system.
- Commission read-only monitoring first.
- Treat command functionality as a separate risk-assessed feature.
- Never automatically replay a pending command after restart or communication recovery.

See [Cybersecurity](docs/CYBERSECURITY.md), [Communication Design](docs/COMMUNICATION_DESIGN.md), and [Commissioning and Testing](docs/COMMISSIONING_AND_TESTING.md).

## 11. Repository structure

```text
industrial_hmi_monitor/
├── .github/
│   └── workflows/
│       └── ci.yml
├── app.py
├── requirements.txt
├── README.md
├── SECURITY.md
├── .gitignore
└── docs/
    ├── TECHNICAL_REPORT.md
    ├── SYSTEM_ARCHITECTURE.md
    ├── COMMUNICATION_DESIGN.md
    ├── COMMISSIONING_AND_TESTING.md
    ├── CYBERSECURITY.md
    ├── PRODUCT_ROADMAP.md
    ├── HMI_SCREENSHOT_REFERENCE.md
    └── OPERATIONS_GUIDE.md
```

## 12. Validation and CI status

The GitHub Actions workflow performs Python syntax compilation and dependency/import checks. These are basic software quality gates only. They do not validate:

- HMI firmware or project compatibility.
- Actual Modbus tag mapping and scaling.
- Physical process behavior.
- Network segmentation or cybersecurity controls.
- Alarm correctness or operator usability.
- Database recovery under fault conditions.
- Command authorization or physical equipment response.
- FAT, SAT, or production acceptance.

A test is complete only when it has been executed on the target or representative test environment and supported by recorded evidence. Planned or documented tests must not be represented as passed.

## 13. Engineering development priorities

1. Harden connection lifecycle and configuration changes.
2. Validate Modbus response types, lengths, and data quality.
3. Add stale-data age and explicit quality states.
4. Add unit tests and simulated Modbus integration tests.
5. Improve alarm deadband, delay, priority, and lifecycle.
6. Introduce real authentication and role-based authorization before any write capability.
7. Add structured logging, database retention, backup, and restore tests.
8. Design a multi-device acquisition layer only after single-device reliability is established.
9. Add water-treatment KPIs with documented formulas and validated inputs.
10. Complete FAT/SAT, cybersecurity review, operator documentation, and controlled release.

## 14. Water-treatment product direction

A future process-specific edition could support monitoring and analytics for water and wastewater treatment, subject to validated tag mapping and process-owner approval:

- SWRO feed, permeate, and concentrate flow.
- Feed, interstage, and discharge pressure.
- Conductivity, temperature, and water-quality indicators.
- Recovery and salt-rejection calculations.
- High-pressure pump power and specific energy consumption.
- Aeration blower energy, runtime, and operating trends.
- DO and NH4 monitoring and ABAC performance indicators.
- Alarm frequency, downtime, and equipment utilization.

Every KPI must have a controlled definition, units, calculation method, source tags, data-quality rules, validation dataset, and process-owner sign-off before it is described as validated or used for operational decisions.

## 15. Contribution and responsible disclosure

Contributions should include a clear problem statement, reproducible steps, expected behavior, observed behavior, and relevant non-sensitive evidence. Do not publish live plant data, credentials, customer information, internal network diagrams, or unredacted configuration exports.

Review [SECURITY.md](SECURITY.md) before reporting a security issue. Use the repository issue tracker for non-sensitive bugs and enhancement proposals.

## 16. Project status statement

This repository is an engineering proof of concept intended to demonstrate industrial data acquisition and visualization. Its current scope is deliberately limited. Production deployment requires code hardening, independent testing, network and identity controls, process validation, formal commissioning, and documented acceptance by the responsible engineering and operations authorities.
