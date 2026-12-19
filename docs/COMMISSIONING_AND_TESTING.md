# Commissioning and Verification Test Plan

**Project:** Industrial HMI Monitor  
**Reference equipment:** Delta DOP-107EV  
**Test type:** Engineering prototype verification  
**Approval status:** Test plan; execution and sign-off are separate

## 1. Purpose

This plan defines a controlled verification sequence for the Industrial HMI Monitor prototype. It covers host preparation, network communication, read-only mapping, engineering conversion, persistence, alarm behavior, resilience, and a separately approved command-path test phase.

The existence of this plan does not mean the tests have passed. Each test must be executed in an approved environment and supported by objective evidence.

## 2. Safety and authorization

- Execute tests on an approved bench or under an authorized site test procedure.
- Obtain process-owner and controls-owner approval before connecting to a live plant network.
- Keep writes disabled for initial commissioning.
- Do not modify PLC safety logic, permissives, trips, or interlocks for dashboard testing.
- Do not use the dashboard to bypass any control or safety function.
- Perform command tests only under a separate written approval and safe test condition.
- Stop testing if unexpected process behavior, device instability, or communication impact is observed.

## 3. Preconditions

Before testing, confirm:
- Approved HMI/PLC project revision is available.
- Device model, firmware, and network details are recorded.
- IP address, subnet, VLAN, gateway, and firewall route are approved.
- Modbus TCP server is enabled and configured.
- Register and coil mapping is reviewed by the controls owner.
- Process owner approves the test window.
- PLC safety interlocks and permissives remain active and unchanged.
- Writes are disabled for read-only phases.
- Host Python and dependency versions are recorded.
- Database path and evidence storage location are prepared.
- A rollback and stop-test procedure is available.

## 4. Baseline configuration

| Parameter | Prototype reference |
|---|---|
| HMI IP | `192.168.10.222` |
| TCP port | `502` |
| Unit ID | `1` |
| Temperature register offset | `0` |
| Temperature divisor | `10` |
| Mode coil offset | `2048` |
| Poll interval | `2 s` default |
| Write enable | `false` |
| Database | Local SQLite |

Confirm each parameter for the actual test installation. Do not copy the reference IP into another plant without network approval.

## 5. Commissioning sequence

### Phase A — Host and network readiness

1. Record OS, Python, application commit, and dependency versions.
2. Create an isolated Python virtual environment.
3. Install dependencies from the repository requirements file.
4. Confirm the monitoring host can reach the approved HMI on TCP/502.
5. Verify firewall rules restrict access to approved hosts.
6. Start the dashboard with writes disabled.
7. Confirm application startup and database creation.

### Phase B — Read-only tag mapping

1. Read the temperature holding register using an independent Modbus client.
2. Record the raw value and timestamp.
3. Compare the independent client result with the dashboard raw register.
4. Compare the calculated engineering value with the HMI display.
5. Repeat at multiple known values or approved simulated conditions.
6. Read the mode coil independently.
7. Compare the coil state with the HMI and PLC status.
8. Confirm the dashboard issues no write requests during this phase.

### Phase C — Persistence and data export

1. Confirm successful acquisition records are stored.
2. Confirm communication-failed attempts are distinguishable from valid samples.
3. Inspect timestamps and engineering units.
4. Export CSV and reconcile a sample of rows with stored database records.
5. Restart the application and verify historical data remains available.
6. Confirm database location and access permissions.
7. Record any gaps, duplicate samples, or timestamp anomalies.

### Phase D — Alarm verification

1. Agree high/low limits with the process owner for the test.
2. Use safe simulated values or an approved test source.
3. Verify high-threshold event creation.
4. Verify low-threshold event creation.
5. Verify event clearing when the condition returns to normal.
6. Verify acknowledgement identity label and time are recorded.
7. Test repeated threshold transitions and observe nuisance/chattering behavior.
8. Record limitations of the current alarm implementation.

### Phase E — Communication resilience

1. Record normal response time and successful polling behavior.
2. Interrupt the approved network path under the test procedure.
3. Confirm the dashboard indicates communication failure.
4. Confirm failed reads are not displayed as fresh measurements.
5. Restore the network.
6. Confirm polling resumes without uncontrolled command replay.
7. Repeat for approved HMI/server restart and host restart tests.
8. Perform a soak test for an agreed duration.
9. Record resource use, error frequency, recovery time, and any database issues.

### Phase F — Command path (separate approval only)

Do not execute this phase unless process owner, controls authority, and site safety/security stakeholders approve it in writing.

1. Confirm the coil address and semantics from approved design documentation.
2. Confirm command polarity and PLC-side permissives.
3. Confirm independent physical equipment feedback.
4. Establish authenticated user identity and authorization controls.
5. Define a safe test condition and rollback procedure.
6. Test successful write/read-back only under approved conditions.
7. Test read-back mismatch and communication loss during the operation.
8. Confirm the audit record accurately describes the result.
9. Confirm no failed or uncertain command is reported as successful.
10. Restore the approved baseline configuration and verify normal operation.

## 6. Verification test matrix

| ID | Test | Expected result | Evidence |
|---|---|---|---|
| VT-01 | Valid holding-register read | Raw value agrees with independent client | Screenshot and recorded raw value |
| VT-02 | Scaling validation | Engineering value agrees at agreed test points | Signed mapping sheet |
| VT-03 | Coil read | Indication agrees with approved HMI/PLC status | Screenshot and reviewer note |
| VT-04 | TCP disconnect | Communication fault is visible | Timestamped log |
| VT-05 | Network recovery | Polling resumes within agreed interval | Recovery log |
| VT-06 | Invalid address / exception | Error reported and invalid data rejected | Diagnostic log |
| VT-07 | Wrong response length | Sample rejected safely | Test log |
| VT-08 | High threshold | Correct high event created | Alarm record |
| VT-09 | Low threshold | Correct low event created | Alarm record |
| VT-10 | Alarm clear / acknowledgement | Lifecycle and acknowledgement recorded | Database evidence |
| VT-11 | Writes disabled | Command controls unavailable | Screenshot and configuration |
| VT-12 | Approved write/read-back | Bit read-back matches request | Approval and audit record |
| VT-13 | Restart persistence | Committed history remains available | Database inspection |
| VT-14 | Soak test | No unexplained crash or resource growth | Soak report |
| VT-15 | Power / host recovery | Defined recovery behavior achieved | Recovery report |
| VT-16 | Unauthorized access | Access denied in secured release | Security test report |
| VT-17 | Database disk full | Controlled failure; no silent corruption | Test log |
| VT-18 | Clock / time sync | Timestamp behavior is consistent | Time comparison |
| VT-19 | CSV export | Export reconciles with stored data | Reconciliation sheet |
| VT-20 | Endpoint configuration change | Client reconnects to the newly selected endpoint | Test log |

## 7. Test execution record

For each test, capture:
- Test ID and title.
- Date/time and timezone.
- Tester and witness.
- Application version and Git commit.
- Host OS, Python version, and dependency versions.
- HMI model, firmware, IP, and project revision.
- PLC model, firmware, and project revision where relevant.
- Preconditions and safety approval reference.
- Exact steps performed.
- Expected and observed result.
- Status: PASS, FAIL, or NOT RUN.
- Evidence file names or links.
- Defect ID and corrective action.
- Reviewer and process-owner approval.

## 8. Acceptance criteria

Numerical acceptance criteria must be agreed before execution. Suggested criteria include:
- Address and scaling correct at every agreed test point.
- No failed read presented as a fresh measurement.
- Communication recovery within the agreed period.
- No unexplained data loss or corruption during tested restart scenarios.
- Alarm behavior accepted against the agreed alarm philosophy.
- Unauthorized command attempts blocked in the secured release.
- No safety function depends on the dashboard.
- All critical defects closed before release.

## 9. Defect severity guidance

| Severity | Definition | Release impact |
|---|---|---|
| Critical | Potential safety impact, unauthorized control, misleading critical data, or data integrity failure | Blocks release |
| High | Major function unavailable or incorrect; recovery or security weakness | Blocks production release until resolved |
| Medium | Limited functional or usability issue with workaround | Review and approve disposition |
| Low | Cosmetic or documentation issue | May be scheduled for later correction |

## 10. Release gate

A test is PASS only when executed and supported by evidence. NOT RUN is not PASS. Open critical defects block release. Command functionality requires a separate safety, authorization, and cybersecurity review. Final acceptance requires approved FAT/SAT records, backup/restore evidence, security review, operator training, support ownership, and a rollback plan.
