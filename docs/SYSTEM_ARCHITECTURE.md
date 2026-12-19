# System Architecture — Industrial HMI Monitor

## 1. Purpose and boundary

This document describes the current single-device prototype and a recommended architecture for a future commercial product. The current implementation is a PC-hosted Streamlit application that communicates with a Delta DOP-107EV HMI over Modbus TCP. It is intended for monitoring and limited, supervised demonstration commands.

The dashboard is not a PLC, safety controller, deterministic control loop, or certified alarm annunciator. Control and safety responsibilities remain in the PLC and designated safety systems.

## 2. Logical architecture

```text
Delta HMI / PLC Modbus TCP server
             |
       OT Ethernet network
             |
       TCP port 502
             |
   Python Modbus communication layer
             |
   Validation / conversion / status
             |
       Application services
       |        |        |
    Trends   Alarms    Command audit
       |        |        |
       +---- SQLite ----+
             |
       Streamlit user interface
             |
       Authorized local operator
```

The diagram is a logical view. It does not imply that authentication, role-based access, or a hardened OT gateway is already implemented.

## 3. Component responsibilities

### 3.1 Device interface

The Modbus client reads the configured holding register and coil. Connection parameters include host, TCP port, device/unit identifier, timeout, and retry count. A production design should isolate each device connection in its own managed worker and prevent overlapping poll operations.

### 3.2 Data validation and engineering conversion

Before a value is accepted as a valid sample, validate the Modbus response, register count, data type, and configured engineering range. For the reference temperature channel, the proposed conversion is:

`Temperature (°C) = Raw unsigned 16-bit register / 10`

This conversion is a project assumption based on the HMI numeric display configuration. Confirm it at several known process values, including a safe simulated value if available. Invalid or stale data must be visibly distinguished from a valid measurement.

### 3.3 Application services

The application services coordinate polling, data persistence, threshold evaluation, alarm acknowledgement, export, and command verification. The user interface should not become the only owner of critical background tasks in a future multi-user or always-on release.

### 3.4 Persistence

SQLite currently stores sample history, alarm events, and audit records. A production implementation should define transaction boundaries, retention, backup, restore, schema migration, disk-full behavior, and integrity monitoring. Consider a managed time-series database only when scale, multi-device throughput, or multi-user reporting requires it.

### 3.5 Presentation

Streamlit provides a rapid operator-facing prototype with live values, trends, alarms, and audit views. Production deployment requires identity management, session controls, access policy, deployment hardening, and usability testing with operators.

## 4. Data model

| Entity | Main information | Purpose |
|---|---|---|
| Sample | timestamp, device, raw value, engineering value, mode, quality, response time | Historical process record |
| Alarm | code, message, active state, raised time, acknowledgement identity/time | Alarm event tracking |
| Audit | operator, requested action/value, read-back, result, timestamp | Supervisory command trace |

The current data model is a prototype and should be reviewed before schema stabilization. Store UTC timestamps internally in a commercial release and display local time consistently.

## 5. Data-quality states

A future product should expose explicit quality states such as GOOD, COMM_LOSS, BAD_RESPONSE, OUT_OF_RANGE, STALE, and CONFIG_ERROR. Never silently convert a communication failure into a plausible process value. Display the timestamp of the last successful sample and the age of that sample.

## 6. Command path and safeguards

The current optional command writes one coil and compares a subsequent read-back. It is disabled by default. Before any deployment with writes:

1. Confirm the coil address and command polarity from the approved PLC/HMI design.
2. Confirm PLC-side permissives and interlocks.
3. Define authorized operator roles and approval requirements.
4. Define command timeout, retry policy, duplicate-command behavior, and failure handling.
5. Test read-back mismatch, communication loss during write, and PLC rejection.
6. Record the operator identity and outcome.
7. Ensure a failed or uncertain command is not reported as successful.

A Modbus coil read-back confirms the stored bit state only; it does not confirm equipment motion or process outcome.

## 7. Scaling to multiple devices

Recommended future design:
- Device registry with unique IDs and validated configuration.
- Independent connection manager per device.
- Per-device poll interval, timeout, retry, and health counters.
- Bounded queues between acquisition and persistence.
- Centralized structured logging.
- Device-level quality and stale-data state.
- Database indexes and retention policies.
- UI filters by site, plant, area, and asset.

## 8. Availability and recovery

Define behavior for HMI reboot, network switch restart, host restart, database lock, disk full, time-source loss, and application upgrade. A production service should start under a restricted OS account, use a supervisor, log startup/shutdown, and recover without uncontrolled command replay. Do not automatically replay a pending control command after restart.

## 9. Architecture decision record

| Decision | Prototype choice | Revisit when |
|---|---|---|
| UI | Streamlit | Multi-role and high-availability needs grow |
| Protocol | Modbus TCP | Additional industrial protocols are required |
| Storage | SQLite | Multi-site or high-throughput requirements arise |
| Deployment | Python host | Customer installer/service lifecycle is defined |
| Device scope | One HMI | Multi-device scheduling is required |
| Command safety | Writes disabled by default | Formal command governance is approved |

## 10. Release acceptance

Architecture is not production-approved until security, reliability, performance, recovery, data integrity, usability, and site acceptance criteria have objective evidence.
