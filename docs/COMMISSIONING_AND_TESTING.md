# Commissioning and Verification Test Plan

## 1. Purpose

This plan defines a controlled path for commissioning the Industrial HMI Monitor prototype against the Delta DOP-107EV reference installation. Tests must be executed on an approved test bench or under an authorized site procedure. The test list is not evidence that testing has passed.

## 2. Preconditions

- Approved HMI/PLC project revision is available.
- Network address, subnet, gateway, and VLAN are confirmed.
- HMI Modbus TCP server is enabled.
- Register/coil map is reviewed by the controls owner.
- Process owner approves the test window.
- Writes remain disabled for initial commissioning.
- PLC safety interlocks and permissives are active and unchanged.
- Database backup location and test evidence folder are prepared.

## 3. Baseline configuration

| Parameter | Baseline |
|---|---|
| HMI IP | `192.168.10.222` |
| Port | `502` |
| Unit ID | `1` |
| Temperature register offset | `0` |
| Temperature divisor | `10` |
| Mode coil offset | `2048` |
| Poll interval | `2 s` default |
| Write enable | `false` |

## 4. Commissioning sequence

### Phase A — Host and network
1. Confirm supported Windows and Python installation.
2. Create a virtual environment and install requirements.
3. Confirm the host can reach the HMI over TCP/502.
4. Confirm firewall rules restrict access to approved hosts.
5. Start the app in monitoring-only mode.

### Phase B — Read-only mapping
1. Read holding register 40001 using an independent Modbus client.
2. Record raw register value and timestamp.
3. Compare dashboard raw value with the independent client.
4. Compare scaled dashboard temperature with the HMI display.
5. Repeat at multiple values or approved simulated conditions.
6. Read coil 02049 and compare with HMI/PLC status.
7. Confirm no writes are issued during this phase.

### Phase C — Data and alarm checks
1. Confirm sample records are written to SQLite.
2. Confirm timestamps and units are correct.
3. Export CSV and compare records with the UI.
4. Test high/low threshold behavior using a safe simulated value.
5. Confirm acknowledgement identity/time is recorded.
6. Restart the app and confirm historical records remain available.

### Phase D — Resilience
1. Disconnect the network under an approved test procedure.
2. Confirm communication failure is visible and no failed read is presented as fresh data.
3. Restore the network and confirm polling recovery.
4. Restart the HMI or test server if approved.
5. Test host restart and database recovery.
6. Perform a soak test for the agreed duration.

### Phase E — Command path (separate approval)
Do not perform this phase unless the process owner and controls authority approve it. Confirm the coil semantics, PLC permissives, physical feedback, operator authorization, and rollback procedure. Use a safe test condition. Validate write/read-back mismatch and communication loss during a command. Never use the dashboard to bypass PLC interlocks.

## 5. Verification test matrix

| ID | Test | Expected result | Evidence |
|---|---|---|---|
| VT-01 | Valid holding-register read | Raw value agrees with independent client | Screenshot and raw value |
| VT-02 | Scaling validation | Engineering value agrees at multiple points | Signed mapping sheet |
| VT-03 | Coil read | Indication agrees with PLC/HMI state | Screenshot |
| VT-04 | TCP disconnect | Communication fault shown | Timestamped log |
| VT-05 | Network recovery | Polling resumes without manual restart | Recovery log |
| VT-06 | Invalid address/exception | Error is reported; invalid data rejected | Diagnostic log |
| VT-07 | High threshold | Correct high event created | Alarm record |
| VT-08 | Low threshold | Correct low event created | Alarm record |
| VT-09 | Acknowledge alarm | Acknowledgement recorded | Database record |
| VT-10 | Writes disabled | Command controls unavailable | Screenshot |
| VT-11 | Approved write/read-back | Requested value matches read-back | Audit record and approval |
| VT-12 | Restart persistence | Previous samples/events retained | Database inspection |
| VT-13 | Soak test | No unexplained crash or resource growth | Soak report |
| VT-14 | Power recovery | Defined restart/recovery behavior achieved | Recovery report |
| VT-15 | Unauthorized access | Access denied in production security design | Security test report |
| VT-16 | Database disk full | Controlled error; no silent data corruption | Test log |
| VT-17 | Clock/time sync | Timestamp behavior is consistent | Time comparison |
| VT-18 | CSV export | Export data matches stored records | Reconciliation sheet |

## 6. Test record template

For each test record:
- Test ID and title.
- Date/time and time zone.
- Tester and witness.
- Application version/commit.
- HMI model, IP, firmware and project revision.
- PLC model, firmware and project revision where relevant.
- Test preconditions.
- Exact steps and observed results.
- Expected result and pass/fail/not-run status.
- Evidence file references.
- Defect ID and corrective action.
- Reviewer approval.

## 7. Acceptance criteria

The customer and engineering owner must approve numerical criteria before testing. Suggested criteria include:
- Correct address and scaling at all agreed test points.
- No false fresh values during communication loss.
- Recovery within the agreed interval after network restoration.
- No loss or corruption of committed historical records during tested restart scenarios.
- Alarm event behavior matches the approved alarm philosophy.
- All unauthorized command attempts are blocked in a secured release.
- No safety function depends on the dashboard.

## 8. Release gate

A test is PASS only when executed and supported by evidence. NOT RUN is not PASS. Open critical defects block release. Command functionality requires a separate safety and authorization review. Final release requires approved FAT/SAT records, backup/restore evidence, security review, operator training, and a rollback plan.
