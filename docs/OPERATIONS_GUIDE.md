# Operations Guide — Industrial HMI Monitor

**Audience:** Automation engineers, commissioning engineers, and authorized technical users  
**Status:** Prototype operating guidance; site procedures take precedence

## 1. Purpose

This guide describes how to start, observe, and safely stop the Industrial HMI Monitor prototype. It does not authorize connection to a live plant or enablement of command writes. Follow site OT, cybersecurity, and operating procedures at all times.

## 2. Before starting

Confirm:
- You are authorized to access the HMI and monitoring host.
- The HMI endpoint and TCP/502 route are approved.
- The HMI/PLC project revision and tag mapping are known.
- The monitoring host is on the approved OT network.
- No credentials or sensitive plant data are exposed in the project folder or terminal.
- The application is configured with writes disabled.
- The database path is valid and has sufficient disk space.

## 3. Start the application

From the repository directory, activate the intended Python environment and run:

```powershell
python -m streamlit run app.py
```

Use the local browser address printed by Streamlit. Do not expose the dashboard to untrusted networks. If remote access is required, use only the site's approved access method.

## 4. Verify read-only operation

1. Confirm the displayed HMI IP, port, and Unit ID.
2. Confirm the temperature register offset and divisor match the approved mapping sheet.
3. Confirm the raw register value agrees with an independent Modbus client.
4. Confirm the engineering value agrees with the HMI display at multiple values.
5. Confirm the mode coil agrees with the approved status source.
6. Confirm communication status and response time are plausible.
7. Confirm historical records are being stored.
8. Confirm command controls remain disabled.

If a value is implausible, stale, or inconsistent, stop relying on the dashboard value and investigate the mapping, communication, and data source. Do not make process decisions from an unverified value.

## 5. Alarm and history review

The Trends tab provides historical temperature samples for the selected time range. The Alarms tab shows recorded threshold events and acknowledgement fields. The Audit tab displays recorded operator actions and acknowledgement events.

The current alarm logic is basic threshold event handling. It does not replace the plant alarm system. Free-text operator names are not authenticated identities.

## 6. Communication fault response

When communication fails:
- Treat the live process value as unavailable.
- Check the device endpoint, network route, firewall, and HMI Modbus server state.
- Do not assume the last displayed value is current.
- Do not repeatedly change network settings without approval.
- Record the fault time and relevant diagnostic message.
- After network restoration, confirm that fresh polling resumes and values agree with the independent source.

Never replay a command after a communication interruption.

## 7. Database and export handling

The application stores records in a local SQLite file. Protect this file as operational data. Exported CSV files may contain sensitive process information and must be stored and shared according to site policy.

Before any deployment, define backup frequency, retention, archive location, restore test, and disk-capacity monitoring. Do not delete or modify the live database as an informal troubleshooting step.

## 8. Stop and restart

To stop the application, use the terminal session running Streamlit and interrupt it using the normal keyboard stop action. Confirm the process has exited before restarting. Do not terminate the host or disconnect network infrastructure as a substitute for a controlled application stop.

After restart:
- Confirm the application version and configuration.
- Confirm database access and history.
- Confirm communication state.
- Confirm writes remain disabled.
- Verify fresh readings before relying on displayed values.

## 9. Command feature restriction

The optional coil-write feature is disabled by default. This guide does not authorize enabling it. Any future use requires separate approval, confirmed coil semantics, PLC-side permissives, authenticated authorization, independent physical feedback, a safe test condition, and documented rollback.

## 10. Escalation

Escalate unexpected process indications, communication instability, database errors, suspected unauthorized access, or credential exposure to the responsible controls, operations, and cybersecurity teams under site procedure. Do not attempt unapproved changes to PLC or safety-system logic.
