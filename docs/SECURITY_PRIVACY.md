# Security and privacy

Threat boundaries are anonymous browser to Django, staff session to restricted data, worker to queue/database/storage, and integration adapter to provider. Require HTTPS, secure cookies, CSRF, strict hosts and trusted proxy configuration, CSP, output escaping, sanitized rich text, and explicit permission checks on each staff endpoint. Route file downloads through MFA-protected authorization and return private no-store headers. Decode and re-encode allowed photos, cap pixel counts, strip metadata and finalize the aggregate multipart estimate and request cap in Phase 5. Prevent spreadsheet formula evaluation on exported untrusted cells. Exclude secrets, customer data and prompts from logs and analytics. Apply rate limits and fail closed at privileged boundaries. Evaluate maintained MFA packages and keep admin access behind the same enforcement.

| Data | Retention starts | Handling |
|---|---|---|
| Quote request | Successful creation | 12 calendar months. Purge notes, delivery attempts, outbox records and linked personal data. Remove expired attachments if any remain. |
| Photos | Attachment creation | 90 days. Delete private object and derivatives, then finalize database state. |
| Discussions | Last stored message, or creation for empty chat | 90 days of inactivity. Consider an absolute maximum before launch. Delete messages and anonymize any nonessential operational references. |

Schedule dry-run reports with aggregate counts. Require business and privacy approval before enabling destructive production retention. Phase 1 delivers no retention jobs. Apply verified record-scoped holds, with reason, review date and authorized release. BC OIPC guidance identifies a one-year minimum from certain decisions affecting individuals. Legal review must determine which records require extended retention, including whether photos or chat were used for such decisions. Until reviewed, keep production purging disabled. Propose encrypted backups expiring after 30 days, subject to owner approval and verified restore tests. Restore in isolation, reapply deletion decisions, and prevent expired data from becoming available again. Keep transient exports out of managed backups.

Provide an owner-operated process to verify identity, find relevant records, securely deliver permitted data, record corrections and resolve exceptions. Confirm BC PIPA and PIPEDA applicability and vendor disclosures before launch. No marketing subscription or unrelated AI training from lead collection.

- [BC OIPC privacy policy guidance](https://www.oipc.bc.ca/documents/guidance-documents/2164)
