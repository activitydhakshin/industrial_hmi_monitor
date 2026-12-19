# Security Policy

## Scope

This repository is an industrial monitoring prototype for a Delta HMI using Modbus TCP. It is not a certified SCADA, safety, or control product.

## Reporting a vulnerability

Please do not disclose vulnerabilities, credentials, plant network details, or exploitable configurations in a public issue.

Use GitHub's private vulnerability reporting feature for this repository if it is enabled. If private reporting is unavailable, contact the repository maintainer privately through a trusted channel and provide a concise description, affected version/commit, impact, and safe reproduction details. Do not include real credentials or sensitive plant data.

## Operational security

- Never expose Modbus TCP (port 502) directly to the public internet.
- Use OT network segmentation and firewall allow-lists.
- Use an approved VPN or secure remote-access gateway; do not port-forward the HMI.
- Keep PLC interlocks, permissives, trips, and emergency shutdowns in the PLC or safety system.
- Keep command writes disabled unless the mapping, authorization, and operating procedure have been formally validated.
- Do not commit credentials, environment files, database files, CSV exports, logs, customer information, or plant network diagrams.
- Rotate any credential that may have been exposed.
