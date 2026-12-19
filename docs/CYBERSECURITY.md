# Cybersecurity Requirements and Deployment Guidance

**Project:** Industrial HMI Monitor  
**Environment:** Industrial OT / HMI monitoring  
**Status:** Security guidance for a prototype; not a certification or completed assessment

## 1. Purpose

This document identifies baseline cybersecurity requirements for developing, testing, and deploying Industrial HMI Monitor. The application communicates with an industrial HMI using Modbus TCP and may store process values and operator event records.

The guidance is intended to reduce exposure of OT assets and protect the monitoring host, application, database, and operational data. It does not claim compliance with any specific standard or that a formal security assessment has been completed.

## 2. Security boundary and safety boundary

The application is a supervisory monitoring prototype. It must not become a safety function, replace PLC interlocks, or provide a mechanism to bypass trips or permissives.

The PLC and designated safety system remain authoritative for:
- Process interlocks and permissives.
- Equipment protection.
- Trips and emergency shutdowns.
- Deterministic process control.

A dashboard status or Modbus bit read-back must not be treated as proof of safe equipment state.

## 3. Network security

### 3.1 Segmentation and access control

- Place the monitoring host and HMI on approved OT network segments.
- Permit TCP/502 only between explicitly approved source and destination addresses.
- Deny unnecessary inbound and outbound traffic.
- Do not expose the HMI or Modbus TCP service directly to the public internet.
- Do not configure consumer router port forwarding to TCP/502.
- Use an approved VPN, jump host, or secure remote-access gateway for authorized support.
- Maintain an OT asset, address, and communication-flow register.
- Review firewall rules periodically and remove obsolete access.

### 3.2 Host hardening

- Run the application under a dedicated, restricted OS account.
- Apply approved operating-system security updates.
- Enable host firewall rules.
- Restrict local administrator access.
- Disable unnecessary services and software.
- Use endpoint protection and monitoring according to site policy.
- Restrict access to the application directory, configuration, database, logs, and backups.
- Synchronize host time with an approved time source.

## 4. Application security

The current prototype does not implement production-grade authentication or role-based authorization. The free-text operator field is an audit label and can be entered by a user; it is not proof of identity.

Before multi-user or command-enabled deployment, implement:
- Authenticated named user accounts or approved identity integration.
- Role-based authorization (for example, viewer, operator, administrator).
- Session timeout and secure session handling.
- Authorization checks on every protected action.
- Separation of configuration administration from process operation.
- Audit records linked to authenticated identities.
- Secure handling of configuration and secrets.
- Input validation for network endpoints, addresses, scaling, and limits.
- Dependency vulnerability review and controlled upgrades.

Do not treat hiding a button in the UI as sufficient authorization. Enforce permissions at the service/action layer.

## 5. Command-path protection

The optional coil write is disabled by default. Keep it disabled until a formal command-path risk assessment and commissioning approval are complete.

Required controls include:
1. Confirm command address and semantics from approved design documents.
2. Confirm PLC-side permissives and interlocks remain authoritative.
3. Require authenticated operator identity and appropriate role.
4. Validate command target and permitted state transitions.
5. Define confirmation and duplicate-request behavior.
6. Define timeout, failure, and communication-loss handling.
7. Verify independent physical feedback where applicable.
8. Log actor, target, requested value, read-back, outcome, and timestamp.
9. Prevent automatic command replay after application restart or reconnection.
10. Provide a documented manual fallback and rollback procedure.

A successful Modbus write or matching coil read-back does not establish that equipment moved or the process reached the requested state.

## 6. Data protection

The SQLite database may contain process history, alarm events, operator labels, and action records.

- Store the database in an access-controlled directory.
- Restrict database and backup permissions.
- Define retention and archival requirements.
- Encrypt backups where required by site policy.
- Protect CSV exports as operational data.
- Avoid copying live plant data to public repositories or personal storage.
- Test backup restoration.
- Monitor disk capacity and database integrity.
- Define secure deletion and retention behavior in accordance with site requirements.

## 7. Secrets and repository hygiene

Never commit:
- Passwords, API keys, tokens, certificates, or private keys.
- Populated HMI communication credentials.
- Customer or site-sensitive network diagrams.
- Unredacted PLC/HMI project exports.
- Live process data or sensitive operator information.
- Database files, logs, or backups containing confidential information.

Use environment variables or an approved secrets manager for runtime secrets. Environment variables are not a complete secrets-management solution if host access or process inspection is uncontrolled.

The repository includes a `.gitignore` to reduce accidental commits of local environments, databases, logs, and secret files. It does not guarantee that a secret cannot be committed. If a credential has been exposed, revoke or rotate it; deleting it from the latest commit is not sufficient because Git history may retain it.

## 8. Logging and audit

Security-relevant events should include:
- Application startup and shutdown.
- Authentication success and failure.
- Authorization denial.
- Configuration changes.
- Device connection and communication failures.
- Command requests and outcomes.
- Alarm acknowledgement.
- Database and export errors.

Logs should use consistent timestamps, avoid storing secrets, and be protected against unauthorized modification. A local SQLite audit table is not inherently tamper-proof. Production audit requirements may require centralized collection and retention.

## 9. Dependency and software supply-chain controls

- Use a controlled Python environment.
- Review dependency versions and security advisories.
- Pin or lock tested versions for controlled releases.
- Update dependencies through reviewed changes.
- Run automated tests before release.
- Protect the default branch with pull-request review and required CI checks where available.
- Review third-party GitHub Actions and pin actions to immutable commit SHAs for hardened production pipelines.
- Generate and retain a software bill of materials where required.
- Sign and version release artifacts where appropriate.

The current CI workflow performs basic syntax and import checks only. It is not a vulnerability scan, penetration test, or production acceptance test.

## 10. Incident response

If unexpected access, unauthorized command activity, credential exposure, or abnormal device behavior is suspected:
1. Follow the site's OT incident-response procedure.
2. Notify the responsible controls, operations, and cybersecurity teams.
3. Isolate the monitoring host only under approved site procedure; do not disrupt safety or process systems.
4. Disable the optional write feature and revoke affected credentials where applicable.
5. Preserve relevant logs and evidence.
6. Review network and application activity.
7. Restore from a trusted configuration and approved backup.
8. Record root cause and corrective actions.

Do not perform ad hoc changes to PLC or safety systems as an incident response to a dashboard issue.

## 11. Security review checklist

| Control | Prototype status | Required action |
|---|---|---|
| Modbus TCP not internet-exposed | Deployment dependent | Verify firewall and network path |
| OT segmentation | Not implemented by application | Confirm site network design |
| Host hardening | Host dependent | Apply site baseline |
| Authentication | Not implemented | Required before multi-user production |
| Role-based access | Not implemented | Required before command enablement |
| Secrets protection | Documentation and ignore rules | Review actual host and Git history |
| Audit protection | Basic local records | Define tamper resistance and retention |
| Backup/restore | Not established | Test and document |
| Dependency scanning | Not established by basic CI | Add controlled scanning |
| Penetration/security test | Not performed | Complete before production |
| Command-path approval | Not approved | Keep writes disabled |

## 12. Responsible vulnerability reporting

Do not publish sensitive exploit details, credentials, or customer data in public issues. Use the private reporting route offered by GitHub if enabled for the repository, or contact the repository maintainer through an approved private channel. Include reproducible technical details without exposing live plant information.
