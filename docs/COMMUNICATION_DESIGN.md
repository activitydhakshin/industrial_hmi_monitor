# Modbus TCP Communication Design

## 1. Scope

This document records the reference communication configuration for the Industrial HMI Monitor prototype. Confirm all values against the active DIAScreen project and the PLC/HMI Modbus server configuration before commissioning.

## 2. Reference endpoint

| Parameter | Reference |
|---|---|
| Device | Delta DOP-107EV |
| Transport | Modbus TCP |
| Host | `192.168.10.222` |
| Port | `502` |
| Unit ID | `1` |
| TCP client | Python / Pymodbus |

The endpoint is a private OT-network address and is not intended to be reachable from the public internet.

## 3. Register and coil map

| Signal | HMI reference | Python protocol offset | Function | Data |
|---|---:|---:|---|---|
| Temperature | 40001 | 0 | FC03 Read Holding Registers | Unsigned 16-bit word |
| Mode status | 02049 | 2048 | FC01 Read Coils | Boolean |

Modbus reference notation often starts at 1 while protocol offsets start at 0. Confirm the exact mapping with an independent client such as ModScan and the configured HMI/PLC memory map.

## 4. Temperature scaling

The DIAScreen numeric display configuration supplied for the reference project is:
- Source: `{EtherLink1}1@R-0`
- Data type: Word (16-bit)
- Format: unsigned decimal
- One fractional digit
- Gain: 1.0
- Offset: 0.0

The prototype uses:

`Temperature = Raw register / 10.0`

Example: raw value 278 displays as 27.8 °C. This is an inferred conversion and must be checked against multiple known readings. Do not apply Float32 word swapping unless the actual device mapping specifies a 32-bit float; the documented reference display is a 16-bit word.

## 5. Mode coil

The reference coil offset is 2048, corresponding to the displayed coil reference 02049 under the assumed one-based notation. The labels ON=AUTO and OFF=MANUAL are not verified. Read-only indication should be commissioned first. Do not enable writes until command polarity and PLC behavior are confirmed.

## 6. Polling and timeout design

The prototype uses a configurable polling interval, socket timeout, and bounded application-level retry count. Commission these values against actual network latency and HMI capacity. Excessively aggressive polling can increase device/network load without improving operator value.

Record:
- Poll request timestamp.
- Response timestamp and elapsed time.
- Function code and address.
- Response validity.
- Communication exception or timeout.
- Last successful sample timestamp.
- Consecutive failure count and recovery event.

A production implementation should use explicit quality states and a defined stale-data threshold.

## 7. Failure handling

| Failure | Required visible behavior | Engineering response |
|---|---|---|
| TCP connect failure | Communication fault | Retry with bounded backoff |
| Read timeout | Failed/stale state | Do not treat as a new sample |
| Modbus exception | Invalid response indication | Log exception details |
| Wrong register count | Bad response | Reject sample |
| Out-of-range value | Bad-quality indication | Investigate mapping/scaling |
| HMI restart | Offline then recovering | Reconnect; no command replay |
| Network restored | Recovery indication | Resume valid polling |

Do not hold a stale value without showing its timestamp and stale/communication status.

## 8. Command write verification

When the command feature is formally approved:
1. Check application write-enable configuration.
2. Validate operator authorization.
3. Validate command value and target address.
4. Write the coil once.
5. Read back the coil.
6. Compare requested and observed values.
7. Store the outcome and diagnostic detail.
8. Report success only for a successful write and matching read-back.

A matching bit read-back does not prove that a pump, valve, blower, or other physical equipment reached its intended state. Equipment feedback and PLC permissives remain authoritative.

## 9. Network design

- Place the HMI and monitoring host on approved OT network segments.
- Permit TCP/502 only from named, approved monitoring hosts.
- Block inbound internet access to the HMI.
- Use a managed firewall and approved remote-access gateway.
- Do not use consumer port forwarding for remote access.
- Maintain an IP address and asset register.

## 10. Commissioning evidence

Capture ModScan screenshots or equivalent evidence for the register and coil, record the raw and engineering values at several operating points, record network latency, and retain a signed mapping sheet with HMI project revision and date.
