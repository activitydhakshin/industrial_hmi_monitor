# OT Cybersecurity and Safety Requirements

## 1. Security objective

Protect process availability, integrity, confidentiality of operational records, and authorized access to the monitoring host. Modbus TCP itself does not provide modern user authentication or transport encryption. Treat the HMI endpoint as an OT asset and isolate it accordingly.

## 2. Network controls

- Do not expose TCP/502 to the public internet.
- Use OT/IT segmentation and a managed firewall.
- Allowlist only the monitoring host(s) that require access.
- Deny all unnecessary inbound and outbound traffic.
- Use an approved VPN or secure remote-access gateway for support.
- Do not connect the HMI directly to public Wi-Fi or an untrusted network.
- Maintain an asset register, IP plan, and network diagram.

## 3. Host hardening

- Run the application under a dedicated, least-privilege OS account.
- Keep Windows and Python dependencies patched through a controlled change process.
- Restrict interactive login and administrative rights.
- Use endpoint protection approved for the OT environment.
- Disable unused services and ports.
- Store the database and logs in access-controlled directories.
- Back up configuration and data to approved protected storage.

## 4. Application security gaps

The current prototype should not be treated as a multi-user secure product. Before customer deployment, implement and test:
- Authentication integrated with the customer's identity policy.
- Role-based authorization for viewing, acknowledgement, configuration, and commands.
- Session timeout and secure session handling.
- CSRF and request-origin protections appropriate to the deployment stack.
- Configuration validation and protection against unsafe changes.
- Secret management; do not commit credentials, tokens, or customer network details.
- Structured security and operator audit logs.
- Dependency vulnerability scanning and release review.

## 5. Command governance

Writes are disabled by default. If commands are required:
1. Define command ownership and permitted roles.
2. Require an approved operating procedure and change control.
3. Confirm command polarity and address against controlled PLC documentation.
4. Keep all permissives and interlocks in the PLC.
5. Require positive equipment feedback where the process needs it.
6. Log operator, target, request, result, and time.
7. Define behavior for timeout, uncertain outcome, duplicate request, and restart.
8. Never replay uncertain commands automatically after restart.

A read-back of a Modbus bit is not proof of physical equipment state.

## 6. Safety boundary

This dashboard is not an emergency stop, safety instrumented function, protective relay, or deterministic process controller. It must not bypass or replace PLC safety logic. Conduct a site-specific risk assessment before connecting any command path.

## 7. Logging and incident response

Record application start/stop, communication faults, configuration changes, user actions, command outcomes, alarm lifecycle events, and software version. Protect logs against unauthorized modification and define retention. Establish an incident process for suspected unauthorized access, abnormal traffic, corrupted data, and host compromise.

## 8. Backup and recovery

Define and test:
- Database backup frequency and retention.
- Offline or protected backup copy.
- Restore procedure and recovery-point objective.
- Application package and configuration backup.
- Software rollback procedure.
- Recovery after host, HMI, switch, or power interruption.

## 9. Deployment checklist

- [ ] OT network owner approves the host and network path.
- [ ] Firewall rules are reviewed and documented.
- [ ] No public port forwarding exists for Modbus TCP.
- [ ] Host account follows least privilege.
- [ ] Authentication and authorization are implemented before multi-user use.
- [ ] Command writes remain disabled unless separately approved.
- [ ] Backup and restore are tested.
- [ ] Vulnerability and dependency review is complete.
- [ ] Security event logging and incident ownership are defined.
- [ ] PLC safety functions remain independent.
