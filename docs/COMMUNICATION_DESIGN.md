# Modbus TCP Communication Design

**Reference device:** Delta DOP-107EV  
**Protocol:** Modbus TCP  
**Client:** Python / Pymodbus  
**Status:** Reference mapping; site verification required

## 1. Purpose and scope

This document defines the reference communication configuration and tag assumptions used by Industrial HMI Monitor. It describes the endpoint, register map, engineering conversion, polling behavior, fault handling, command verification, and commissioning evidence.

All values in this document are reference values for the prototype. Confirm them against the approved DIAScreen project, PLC/HMI configuration, and actual network installation before use.

## 2. Reference endpoint

| Parameter | Reference value | Verification requirement |
|---|---|---|
| HMI | Delta DOP-107EV | Confirm model and firmware |
| Transport | Modbus TCP | Confirm server enabled |
| Host | `192.168.10.222` | Confirm address and subnet locally |
| TCP port | `502` | Confirm server port |
| Unit ID | `1` | Confirm HMI/server configuration |
| Client | Python / Pymodbus | Confirm installed version |
| Network | Private OT Ethernet | Confirm approved VLAN and firewall path |

The reference address is not a public endpoint. Do not expose TCP/502 to the internet. Only approved monitoring hosts should be permitted to communicate with the HMI.

## 3. Reference register and coil map

| Signal | HMI reference notation | Protocol offset | Function | Data type | Status |
|---|---:|---:|---|---|---|
| Temperature | 40001 | 0 | FC03 — Read Holding Registers | Unsigned 16-bit word | Verify |
| Mode status | 02049 | 2048 | FC01 — Read Coils | Boolean | Verify |

Modbus reference notation often begins at one while protocol offsets begin at zero. Different tools may display addresses differently. Use an independent client to confirm the actual offset and compare the raw result with the approved HMI/PLC memory map.

## 4. Temperature data representation

The reference DIAScreen numeric display configuration is described as:
- Source: `{EtherLink1}1@R-0`
- Data type: Word (16-bit).
- Format: unsigned decimal.
- Display precision: one fractional digit.
- Gain: 1.0.
- Offset: 0.0.

The prototype conversion is:

`Temperature (°C) = Raw register / 10.0`

Illustrative example: raw value 278 corresponds to 27.8 °C under this assumed scaling.

This conversion is inferred from the display configuration and must be validated at multiple known operating points. Record the raw register, HMI displayed value, dashboard value, engineering unit, timestamp, and HMI project revision. Do not assume a 32-bit float or apply word swapping unless the actual tag definition specifies it.

## 5. Mode coil interpretation

The prototype uses coil offset 2048. The application currently labels coil ON as AUTO and OFF as MANUAL. This polarity and semantic mapping are not verified.

Commission read-only indication first. Confirm:
- Exact coil address.
- Whether the coil is status or command.
- Whether ON represents AUTO or another state.
- Whether PLC logic can overwrite or reject a command.
- Whether a separate physical equipment feedback is available.

Do not enable writes based only on the label shown in the dashboard.

## 6. Polling and timeout design

The prototype defaults to a two-second polling interval, two-second socket timeout, and two application-level read attempts. These are configurable defaults, not guaranteed optimum settings.

Tune values against actual HMI capacity, network latency, number of clients, and required display update rate. Excessive polling can increase network and device load without delivering useful operator benefit.

A production acquisition record should include:
- Request timestamp and response timestamp.
- Device and tag identity.
- Function code and address.
- Response validity and returned item count.
- Raw value and engineering value.
- Response duration.
- Quality state.
- Error category and diagnostic detail.
- Last successful sample timestamp.
- Consecutive failure count and recovery event.

## 7. Connection lifecycle

The current manager attempts to reuse a connected client and closes it after communication exceptions. A known improvement is to detect endpoint changes: if IP address or port changes, close the old client and establish a new connection using the updated configuration.

A production client manager should:
1. Validate endpoint configuration before connection.
2. Reconnect when endpoint or connection settings change.
3. Apply bounded retries and controlled backoff.
4. Serialize requests per connection.
5. Validate each response type and payload length.
6. Close failed or stale sockets.
7. Track connection state independently from last-good data.
8. Avoid automatic command replay after reconnection.

## 8. Failure handling requirements

| Failure condition | Required application behavior | Diagnostic action |
|---|---|---|
| TCP connect failure | Mark device unavailable | Log endpoint and exception |
| Read timeout | Mark sample unavailable/stale | Record timeout and last-good age |
| Modbus exception response | Reject sample | Record exception code |
| Wrong response type | Reject sample | Record protocol mismatch |
| Wrong register/coil count | Reject sample | Record expected and received count |
| Invalid engineering value | Mark bad quality | Check scaling and mapping |
| HMI restart | Show offline/recovering state | Reconnect without command replay |
| Network restored | Resume validated polling | Record recovery time |
| Endpoint changed | Recreate client | Log configuration revision |

Never present a failed read as a fresh value. If the last valid value remains visible, label it as stale and display its age.

## 9. Command write verification

The optional prototype command path writes a coil and reads it back. It is disabled by default and must remain disabled unless separately approved.

Before a command can be used in an operational setting:
1. Confirm the coil is an approved command address, not merely a status bit.
2. Verify command polarity and state semantics.
3. Verify PLC-side permissives and interlocks.
4. Require authenticated identity and appropriate role.
5. Define confirmation, timeout, retry, duplicate-command, and failure behavior.
6. Write only once unless a formally approved retry policy permits otherwise.
7. Read back the bit and compare it with the request.
8. Verify physical equipment feedback independently.
9. Record the request, actor, timestamp, result, and diagnostic details.
10. Report only the result that the evidence supports.

A matching coil read-back does not prove that a physical device moved or that a process objective was achieved.

## 10. Network design requirements

- Place the HMI and monitoring host on approved OT network segments.
- Allow TCP/502 only from explicitly authorized hosts.
- Block inbound internet access to the HMI.
- Use a managed firewall and approved remote-access gateway.
- Do not use consumer router port forwarding.
- Maintain an asset and IP address register.
- Monitor unexpected connection attempts where site infrastructure supports it.
- Protect configuration exports and screenshots from credential disclosure.

## 11. Commissioning evidence

Retain:
- Approved HMI and PLC project revisions.
- Device model and firmware.
- Tag mapping and addressing sheet.
- Independent Modbus client screenshots or logs.
- Raw and engineering values at multiple test points.
- Network response-time measurements.
- Communication-loss and recovery records.
- Reviewer and process-owner approval.

The screenshots in the repository are supporting project references. They do not replace an approved, signed commissioning record for a specific installation.
