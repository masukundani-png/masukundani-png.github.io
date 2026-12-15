# Security, Privacy and POPIA Readiness

This checklist is a design baseline, not a legal opinion or compliance certification.

## Tenant and access controls
- [ ] RLS enabled on every tenant-owned table.
- [ ] Cross-tenant SELECT/INSERT/UPDATE/DELETE tests.
- [ ] Composite tenant-aware foreign keys.
- [ ] Manager scope is limited to assigned teams.
- [ ] Employee self-service is limited to own permitted records.
- [ ] Sensitive fields separated or separately protected.
- [ ] Storage bucket policies mirror database permissions.
- [ ] No service-role key in browser bundle.

## Application security
- [ ] MFA for privileged roles.
- [ ] Secure invitations and account recovery.
- [ ] Rate limiting and abuse controls.
- [ ] Server-side schema validation.
- [ ] File size, MIME and extension validation.
- [ ] Malware scanning for uploads.
- [ ] Short-lived signed URLs.
- [ ] Audit events for sensitive changes and exports.
- [ ] Dependency and vulnerability scanning.

## Privacy operations
- [ ] Identify customer and SaaS provider responsibilities under POPIA.
- [ ] Written operator/data-processing agreements.
- [ ] Privacy notices and lawful-purpose documentation.
- [ ] Data minimisation and retention schedule.
- [ ] Data subject access and correction process.
- [ ] Deletion, restriction and export process.
- [ ] Breach detection and notification playbook.
- [ ] Subprocessor register and cross-border transfer assessment.
- [ ] Information Officer and customer escalation procedures.

## Operational controls
- [ ] Encrypted backups.
- [ ] Restore drill and recovery objectives.
- [ ] Production monitoring and alerting.
- [ ] Incident response runbook.
- [ ] Independent penetration test before broad commercial launch.

Obtain South African legal/privacy review for POPIA, BCEA, LRA, EEA and all employment policy templates.
