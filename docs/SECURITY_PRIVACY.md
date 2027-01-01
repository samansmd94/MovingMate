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

## Phase 3 language switching

The language cookie holds only a supported code for 365 days with HttpOnly, SameSite=Lax and Secure under HTTPS. Language changes use CSRF-protected POSTs to known routes. Quote switching renders the submitted fields from the same request, preserving validation feedback when previously validated. The response is no-store. There is no separate draft record, browser storage, URL payload or expiry job. Leaving the form discards its temporary values. Successful submissions retain only the internal confirmation identifier in the session.

The external demo retains its isolated database, host checks, secure cookies, noindex headers and a shared 30-per-hour quote POST limit across every locale and the legacy endpoint. Staff and admin remain excluded. Future file uploads require separate private handling.

## Phase 4 public pages

The public information pages are read-only. Checklist selections remain in the page and collect no personal data. Contact uses the existing quote form. The draft privacy notice identifies the 365-day language preference, session-bound confirmation, proposed retention periods and inactive photo and chat features. The terms distinguish estimates from bookings. Both pages require owner and legal review before publication.

The demo error templates avoid database lookups and omit request details. Existing host checks, CSRF, secure cookies, rate limits, isolated database and staff restrictions remain in effect. The external demo remains noindex. No production routes or services were activated.

## Phase 4.9 media and customer trust

Use only approved local media with publication status, documented consent, a poster, captions and a transcript. Validate rights and the actual files before publication. Obtain permission for people, voices, employees and private property. Check each frame for addresses, documents, phone numbers, plates, sensitive belongings and identifiable children. Exclude unapproved material. Keep consent records private and use an opaque reference.

For withdrawal, disable publication, remove the source and poster from public delivery, invalidate cached copies and confirm removal. Record the request and its resolution. No public media uploads or third-party embeds are enabled. Quote collection, CSRF, secure cookies, rate limits, session isolation and external-demo access controls remain in effect.

## Phase 4.10 preview isolation

Development drafts and neutral placeholders require DEBUG and the local URL configuration. Native access requires loopback. The Compose web service binds to loopback and explicitly enables private IPv4 bridge requests with a local host. Never expose this development configuration through a tunnel. The external demo suppresses these previews. Keep real reviews, ratings, videos and customer information out of fixtures. Verify provenance, permission, captions and privacy before publication.

## Phase 4.11 checks

Tests rejected unknown slugs, traversal attempts, unsupported locales and nonlocal requests. The reader escaped HTML and withheld unsafe link destinations. The private bridge opt-in still requires development settings, DEBUG, a local host and an eligible peer. External and production routing exclude drafts. The bootstrap script declares NOCREATEDB for the application role and CREATEDB for movemate_test. Both are non-superusers without CREATEROLE. Verify the running cluster separately.

## Phase 5 photos and privacy

Local development accepts up to ten JPEG, PNG or WebP images. Each original is 1–5,000,000 bytes, up to 50,000,000 bytes combined. The multipart limit is 51,000,000 bytes, including overhead. Django uses temporary file uploads and a separate 64 KiB non-file limit. The process-local multipart limit is 30 attempts per hour. This shared limit needs distributed abuse controls before release.

Pillow checks the actual format and frames, verifies and decodes each image independently, rejects dimensions above 8192 per side or 24 million pixels and preserves its decompression protections. Orientation is corrected and the result is flattened onto white, resized within 2400 × 2400 and encoded as a fresh JPEG up to 5 MB. No original filename, EXIF, location data or comment is persisted. Re-encoding does not replace malware scanning.

Private storage uses owner-only directories and files, UUID names, exclusive creation and no-follow descriptor-relative access. Staff downloads require an authenticated active staff member, matching quote and attachment, unexpired metadata and a matching regular file. Responses are private, no-store, nosniff downloads. External demo rejects multipart requests and retains its existing shared limit. Production remains health-only.

The quote deadline uses 12 calendar months in Vancouver. Photo access expires after 90 days. Both periods are settings. No automatic deletion is enabled. Reconciliation defaults to reporting missing references, unreferenced JPEGs older than 24 hours and expired submission keys. The explicit local --apply option deletes only those orphans and expired keys. A PostgreSQL advisory lock excludes active photo submissions. Referenced photos and quotes require a separately approved purge process with legal-hold checks and recoverable storage deletion.

## Sprint 1 staff security

Use trusted local provisioning and enroll immediately. Verify the staff member's identity before issuing credentials or resetting access. Authenticator setup is available only after a valid staff password. PyOTP checks the current 30-second step and a locked factor rejects reuse. Fernet protects the seed with an independent `MOVEMATE_MFA_KEY`. Eight randomly generated recovery codes are hashed with Django password hashers and consumed once. The QR and codes are sensitive. Keep them out of logs, tickets and screenshots.

A password creates a five-minute challenge. Successful MFA rotates the session. Every protected request checks active staff status, enrollment generation, 30 minutes of inactivity and eight hours maximum. Separate password and MFA limits allow eight attempts per five minutes per account and connected peer. Redis failure blocks verification. Production requires a private authenticated Redis service, verified proxy identity, HTTPS, secure cookies and managed secrets before enabling staff. The production URL configuration remains health-only. External demo and Django admin have no staff routes.

For lost access, use a spare recovery code with the password. If unavailable, a trusted operator verifies identity independently and runs `docker compose exec web python manage.py reset_staff_access manager`. Confirm RESET and enter the replacement password interactively. This revokes old credentials, factors and sessions. Re-enroll immediately. Treat any compromised factor or code as grounds for reset.

Audit records contain action, time, actor when known and an optional numeric target. They exclude note text, credentials, customer details and email bodies. Keep CSV exports private and remove them when no longer needed. Production still requires distributed public abuse controls, audit retention and a security review.

## Sprint 2 safeguards

Staff management, preview, publication and conversation review require the existing MFA guard. POST actions require CSRF. Image uploads require acknowledgement, decoding and re-encoding, then separate staff approval. Public delivery also requires a published reference. Customer videos require pre-cleared local assets, captions, transcript and consent evidence. A staff acknowledgement alone cannot establish consent.

Chat stores topics and source references for a 90-day retention window. It does not retain raw messages. A signed 15-minute review binds the normalized fields to the conversation and language. Explicit confirmation submits the quote once. The existing quote and photo retention rules apply. Run `python manage.py chat_retention` for aggregate counts only. Scheduled deletion, legal holds and backup expiry remain future work.

## Sprint 3 safeguards and retention

The local application uses Redis-backed quote and upload limits by connected peer, with separate chatbot and staff limits. Cache failure blocks sensitive submissions. The demo retains its isolated single-worker limit. Treat forwarding headers as untrusted until a verified proxy strips incoming values. Enforce request-size caps at the proxy. The CSP restricts scripts and requests to the same origin, blocks framing and objects and allows inline styles for motion. Verify CSP and static delivery at the edge.

Scheduled retention defaults to aggregate reporting. Use `python manage.py retention` for a dry run. The default batch is 100 and the maximum is 500. Quote expiry follows calendar months from submission. Photo and chat expiry use their stored timestamps. Destructive enforcement requires separate operational approval and an enabled setting. Never enable it against owner data during development.

An authorized operator records the reason, affected record, review date, approval and release in a restricted register. Use the legal_hold management command with the record kind, primary key, hold or release action, approved numeric case reference and explicit confirmation. The audit stores the case reference without customer data. Reconcile missing or orphaned photos and check storage errors before release. Restore backups in isolation, reapply holds and recorded deletions, reconcile files and verify access before reopening. Approve encrypted backup expiry and a deletion register before turning on enforcement.

Review [BC retention guidance](https://www.oipc.bc.ca/documents/guidance-documents/1371#page=40) and [Canadian privacy principles](https://www.priv.gc.ca/en/privacy-topics/privacy-laws-in-canada/the-personal-information-protection-and-electronic-documents-act-pipeda/p_principle/principles/p_use). Decisions directly affecting individuals can require at least one year of retention after use. Obtain legal review of applicable jurisdictions, purposes, consent, access, deletion, legal holds, analytics and backups before publication.
