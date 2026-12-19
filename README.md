[Delta HMI Dashboard.pdf](https://github.com/user-attachments/files/36584646/Delta.HMI.Dashboard.pdf)
<img width="1232" height="424" alt="reading temperature in modscan" src="https://github.com/user-attachments/assets/9edec26a-cb05-4c27-8b4d-084860ddca70" />
<img width="687" height="374" alt="modbus" src="https://github.com/user-attachments/assets/568d8148-27b0-4ce8-99f5-d050a00fa3c8" />
<img width="1323" height="694" alt="modscan" src="https://github.com/user-attachments/assets/6eabfb25-aafe-476b-8bd3-132bd064c6ec" />
<img width="524" height="443" alt="bp" src="https://github.com/user-attachments/assets/c27bcc08-525f-4e64-88c1-429820e1b05b" />
# Industrial HMI Monitor

A Python-based industrial monitoring prototype for Delta DOP-series HMIs using Modbus TCP. The initial reference implementation reads a temperature register and a mode-status coil, persists telemetry and events in SQLite, presents trends and alarm records, and supports an explicitly gated supervisory coil command.

> **Engineering status — prototype.** This repository is not a certified SCADA, safety, or control system. It has not passed site FAT/SAT or production acceptance. Keep all process interlocks, permissives, trips, and emergency shutdown functions in the PLC or designated safety system. Do not enable remote writes until the command mapping and operating procedure are formally validated.

## Reference installation

| Parameter | Baseline |
|---|---|
| HMI | Delta DOP-107EV |
| Protocol | Modbus TCP |
| Reference IP | `192.168.10.222` |
| TCP port | `502` |
| Unit ID | `1` |
| Temperature | Holding-register protocol offset `0` (often displayed as 40001) |
| Temperature conversion | `raw / 10` (must be confirmed at multiple values) |
| Mode status | Coil protocol offset `2048` (often displayed as 02049) |
| Writes | Disabled by default |

Modbus documentation and software differ in whether addresses are displayed as one-based reference numbers or zero-based protocol offsets. Verify each address in the HMI project and with an independent Modbus client. The temperature scaling is inferred from the DIAScreen numeric display configuration; verify it against actual readings. The assumption that coil ON means AUTO and OFF means MANUAL is **not verified**.

## Capabilities in the current prototype

- Modbus TCP polling of a holding register and coil.
- Configurable connection settings and bounded read retries.
- Communication status and response-time display.
- SQLite storage for samples, alarm events, and command audit records.
- Basic high/low threshold event creation and acknowledgement.
- CSV export of available history and audit data.
- Optional coil command with read-back comparison; disabled unless `ENABLE_WRITES=true`.

The implementation is intentionally a single-device prototype. The presence of an audit record or coil read-back does not establish that a physical process reached the requested state.

## Quick start — Windows PowerShell

```powershell
cd path\to\industrial_hmi_monitor
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open `http://localhost:8501` on the host PC. Use `python -m streamlit` rather than relying on a globally installed `streamlit` executable.

## Configuration

The app provides runtime fields for device connection and register settings. The following environment variables establish defaults:

| Variable | Default | Meaning |
|---|---:|---|
| `HMI_IP` | `192.168.10.222` | HMI address |
| `HMI_PORT` | `502` | Modbus TCP port |
| `HMI_UNIT_ID` | `1` | Modbus unit/device identifier |
| `TEMP_REGISTER` | `0` | Holding-register offset |
| `MODE_COIL_ADDRESS` | `2048` | Coil offset |
| `TEMP_DIVISOR` | `10` | Raw value divisor |
| `POLL_SECONDS` | `2` | Polling interval |
| `MODBUS_TIMEOUT` | `2` | Socket timeout in seconds |
| `MODBUS_RETRIES` | `2` | Application-level read attempts |
| `HMI_DB_PATH` | `~/Documents/Delta_HMI_Logs/industrial_hmi.db` | SQLite file location |
| `ENABLE_WRITES` | `false` | Enables the supervisory command controls when true |

To enable writes only after formal review:

```powershell
$env:ENABLE_WRITES="true"
python -m streamlit run app.py
```

Do not use this setting as a substitute for user authentication, authorization, PLC permissives, or a site-approved operating procedure.

## Data and operational considerations

SQLite is used for local persistence. Establish a documented backup schedule, retention policy, disk-capacity monitoring, time synchronization, and restore test before deployment. Protect the database because it may contain process history and operator actions. Do not assume a local SQLite file is a tamper-proof audit system.

## Safety and cybersecurity

- Never expose Modbus TCP port 502 directly to the public internet.
- Place the host and HMI in an appropriately segmented OT network.
- Apply firewall allow-lists so only approved hosts can reach the HMI.
- Use an approved VPN or secure remote-access gateway for support; do not port-forward the HMI.
- Restrict OS access, protect backups, and use named accounts in any production version.
- Keep safety interlocks, permissives, trips, and emergency shutdowns in the PLC/safety system.
- Start with monitoring-only operation. Validate any command path separately under an approved risk assessment.

## HMI configuration and demonstration reference

The supplied DIAScreen and dashboard screenshots are documented in words in [HMI Screenshot Reference](docs/HMI_SCREENSHOT_REFERENCE.md). It describes the numeric-display examples (16-bit Word, 32-bit Double Word and 32-bit floating point), the temperature tag configuration, Modbus communication settings, historical-data buffer/CSV fields, internal-memory tags, HMI firmware information, and the two-page dashboard demonstration.

The reference also distinguishes the serial Modbus RTU configuration shown in one DIAScreen view from the Modbus TCP connection used by the Python dashboard. Do not treat these as the same link. A screenshot containing a populated password field was intentionally excluded; change any credential that may have been exposed and redact secrets from future evidence.

## Repository map

```text
industrial_hmi_monitor/
├── .github/workflows/ci.yml
├── .gitignore
├── app.py
├── requirements.txt
├── README.md
├── SECURITY.md
└── docs/
    ├── TECHNICAL_REPORT.md
    ├── SYSTEM_ARCHITECTURE.md
    ├── COMMUNICATION_DESIGN.md
    ├── COMMISSIONING_AND_TESTING.md
    ├── CYBERSECURITY.md
    ├── PRODUCT_ROADMAP.md
    └── HMI_SCREENSHOT_REFERENCE.md
```

## Automated checks

A GitHub Actions workflow runs a Python syntax compilation, installs the declared dependencies, and verifies the primary imports on pushes and pull requests to `main`. Passing these checks does not prove Modbus communication, HMI compatibility, process correctness, or production readiness; hardware commissioning remains mandatory.

## Contributing and security

Please open an issue for a reproducible bug or proposed improvement, without including confidential plant information. See [SECURITY.md](SECURITY.md) before reporting a vulnerability. Do not upload credentials, live plant data, database files, or customer-specific network details.

## Validation status

The software source and documentation are provided as a prototype baseline. Hardware acceptance, long-duration soak, recovery, security, and command-path tests must be performed on the target HMI/PLC setup and recorded with evidence. See the commissioning and testing document. Do not mark planned tests as passed without execution.
