# HMI Screenshots and Demonstration Reference

This document describes the engineering evidence supplied for the Delta DOP-107EV / DIAScreen prototype. The source screenshots are represented here in words so that the project configuration and demonstration remain understandable even when image files are not included in the repository.

> **Evidence note:** These are descriptions of user-supplied screenshots, not independently verified commissioning results. Screenshots show configuration and software views; they do not by themselves prove live process accuracy, device behavior, or production readiness.

## 1. Numeric display — unsigned 16-bit word

One DIAScreen Numeric Display configuration shows:
- Read address: `{Link2}13@RW-0001`
- Data type: Word
- Data format: Unsigned Decimal
- Integer digits: 2
- Fractional digits: 2
- Gain: 1.0
- Offset: 0.0
- Preview value: 12.34

This is an example of a 16-bit unsigned register rendered with two decimal places. The displayed precision is not necessarily a scaling operation: confirm whether the HMI memory already contains a scaled integer, and document the exact engineering conversion separately.

## 2. Numeric display — unsigned 32-bit word

Other DIAScreen configuration examples show Double Word (32-bit) with Unsigned Decimal formatting:
- One object uses `{Link2}13@RW-0002`, six integer digits and one fractional digit.
- Another object uses `{Link2}10@RW-8A`, eight integer digits and two fractional digits.
- Gain is 1.0 and offset is 0.0 in the shown examples.

A Double Word occupies two 16-bit registers. Confirm register order, signedness, byte/word order, and the source device's data representation before decoding a 32-bit value in an external application.

## 3. Numeric display — floating-point value

A further DIAScreen object shows:
- Read address: `{Link2}15@RW-84`
- Data type: Double Word
- Data format: Floating
- Integer digits: 4
- Fractional digits: 3
- Gain: 1.0
- Offset: 0.0
- Preview value: 1234.567

This is a 32-bit floating-point display example. It is distinct from the temperature reference object documented in the communication design, which is configured as a 16-bit Word. Do not infer that every HMI numeric object uses the same data type.

## 4. Temperature numeric display — reference mapping

The supplied reference temperature display configuration shows:
- Source: `{EtherLink1}1@R-0`
- Data type: Word (16-bit)
- Format: Unsigned Decimal
- Integer digits: 3
- Fractional digits: 1
- Gain: 1.0
- Offset: 0.0
- Display range: 0.0 to 999.9

The prototype interprets a raw value of 278 as 27.8 engineering units using `temperature = raw / 10.0`. This relationship is inferred from the one-decimal display convention and observed test value. Validate it against multiple known readings and the actual PLC/HMI tag definition before operational use. Confirm the unit is °C at the source.

## 5. Modbus communication setup

A DIAScreen Device Communication view shows a configured Modbus link named `Link2` with:
- Manufacturer/protocol: Modbus
- Series: RTU Hex Address (Master)
- Multi-Drop: Host
- PLC station: 1
- Interface: RS485
- Data bits: 8
- Stop bits: 1
- Baud rate: 9600
- Parity: None
- Communication delay: 5 ms
- Connection timeout: 1000 ms
- Connect retries: 2

This screenshot represents a serial Modbus RTU link configuration. It should not be confused with the separate Modbus TCP endpoint used by the Python dashboard. The active link and transport must be checked in the actual project before commissioning.

## 6. Historical data buffer and CSV fields

The supplied DIAScreen history configuration shows a buffer sampling setup with:
- Address: `{Link1}5@D700`
- Read length: 76 words
- Sample number: 1000
- Active-bit option enabled at `{Link1}5@M1013`
- Timestamp stamping enabled
- Time format: `hh:mm:ss`
- Date format: `dd/mm/yy`

The CSV Fields dialog lists process columns such as pH meter, ORP, TDS 1, TDS 2, PSF inlet flow/temperature, UF inlet flow/total, RO feed flow/temperature, ERD low-pressure outlet, and booster-pump values. The screenshots show the beginning of the configured list; the full tag list and data positions should be taken from the current DIAScreen project, not reconstructed from the partial view.

This HMI-side buffer is separate from the Python application's SQLite database and CSV exports. Define which system is the authoritative historian before using the data for reporting or compliance.

## 7. Tag and internal memory configuration

A DIAScreen tag view shows an internal memory variable:
- Tag name: `T1`
- Type: WORD
- Address: `EM0 100`
- Description: `TAG 1`

The internal-memory input dialog shows choices for Device (Word), Device (Bit), Internal Memory (Word), Internal Memory (Bit), and Constant. A device-type list includes memory areas such as `$`, `$M`, `*$`, `*D$`, and EM memory areas. Select the memory area and address according to the HMI model's documented memory map; do not assume an address is valid on a different model or firmware.

## 8. HMI model and firmware information

A DIAScreen system-information view identifies:
- Model: Delta DOP-107EV
- Firmware version: Ver-1.0144.5.3
- OS version: Ver-2.0208
- System version: Ver-1.0056.5
- ICT version: Ver-311
- FlashROM size: 256M

The view also displays communication read/write counters for COM ports. These are diagnostic counters from the pictured HMI at that moment, not a guaranteed current health status.

## 9. Dashboard demonstration — two-page PDF

The supplied two-page dashboard demonstration PDF is described as follows:

### Page 1 — live monitoring overview
- Delta HMI monitoring dashboard overview.
- Modbus TCP connection configuration.
- Live temperature display.
- AUTO/MANUAL mode indication/control area.
- Communication status indication.

### Page 2 — trends and records
- Temperature trend chart.
- Recent temperature history.
- CSV logging location and export context.

The dashboard is a monitoring prototype. The AUTO/MANUAL command path must remain disabled until the coil address, polarity, PLC permissives, operator authorization, and safe test procedure are verified. A successful Modbus write/read-back does not prove equipment movement or process response.

## 10. Security handling of screenshots

A supplied communication-configuration screenshot visibly contains a password field with a populated value. It is deliberately not reproduced or published in this repository. Treat the displayed credential as exposed: change it in the relevant HMI/project configuration if it is or was active, and do not reuse it elsewhere. Before publishing future screenshots, redact passwords, tokens, private keys, personal data, and sensitive network details.

## 11. Engineering validation checklist

Before treating any mapping in these screenshots as an approved product configuration:
1. Confirm the active HMI project revision and device model.
2. Confirm whether each link is Modbus RTU or Modbus TCP.
3. Verify each address and offset with an independent Modbus client.
4. Verify 16-bit versus 32-bit type, signedness, and word order.
5. Validate engineering scaling against at least three known values across the operating range.
6. Verify timestamp source, time zone, and clock synchronization.
7. Reconcile HMI history exports with the Python database.
8. Record commissioning evidence and approval.

Related documents: [Communication Design](COMMUNICATION_DESIGN.md), [Technical Report](TECHNICAL_REPORT.md), [Commissioning and Testing](COMMISSIONING_AND_TESTING.md), and [Cybersecurity](CYBERSECURITY.md).
