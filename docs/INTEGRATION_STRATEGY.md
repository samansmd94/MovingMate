# Integration strategy

| Capability | Local and test behavior | Production activation and fallback |
|---|---|---|
| AI chat, writing and translation | Deterministic provider fixtures | Feature-specific enablement and validated credentials, models, timeout, limits and budget. Approved knowledge only. Degrade to contact/quote options. Articles and translations remain drafts. |
| Google Places | Deterministic suggestions | Enable after credentials, billing and terms review. Preserve editable manual address fields. |
| Google reviews | Fixtures in test and an empty public state | Verify Business Profile, provider availability, quotas, price, coverage and display terms. Label filtered selection, include attribution and source links. Keep empty state until approved. |
| Email | Mailpit locally, in-memory tests | Configure verified sender and approved provider. Surface outbox failures and retry from dashboard. |
| Storage | Separate local private and public namespaces | Select provider and test authorization, deletion, recovery and backup behavior before activation. |
| Analytics/Search Console | Off | Verify ownership and enable only approved privacy-conscious events after consent review. |

Keep secrets server-side. Validate enabled providers at startup or through explicit readiness checks. Fail production configuration for mock provider modes likely to mislead users. Use provider-scoped timeouts, bounded retries and deterministic failure tests. Chat tools have no direct permission to write quotes. A structured browser action and explicit confirmation invoke the application service.

Google Places review coverage and Business Profile API access must be verified before depending on eligible five-star results. If the authorized source cannot support the requested experience, propose keeping the empty state or linking to the verified profile for owner approval.

- [Google Places display policies](https://developers.google.com/maps/documentation/places/web-service/policies)

## Phase 5 boundaries

Manual address fields remain independent of provider credentials. Future Places suggestions must preserve manual input and require explicit activation. Phase 6 can consume pending customer and staff intents by quote ID and kind. Recipient resolution, retries and dispatch remain separate. No live integrations are active.

## Sprint 1 delivery policy

Capture requires development settings, explicit `MOVEMATE_CAPTURE=1`, local SMTP on port 1025 and fictional example.test recipients. The worker uses a five-second transport timeout. Tests use in-memory mail. Production and external demo keep delivery disabled. Historical disabled intents cannot be activated by changing environment settings or using the staff controls.

Customer mail uses the stored language, plain text and HTML with Persian RTL. Company mail is English with limited contact information. Both omit photos and addresses. The dashboard link requires an allowed origin. Verified contact information is optional. The translation drafts require qualified review and source-revision approval before live use. A future live channel requires a separate release, verified sender and recipient, approved content, TLS, credentials and a new activation boundary.

The sweep handles up to ten expired leases and ten eligible sends. Transient refusals or connection refusal schedule a retry after 30 seconds, doubling to a 1,800-second base cap with up to ten seconds of jitter. The default is five attempts per cycle. Permanent refusal and exhaustion stop. An expired 120-second lease, uncertain connection loss or unknown result requires manual review. SMTP acceptance can precede a failed database write. Submission records transport acceptance only. Exactly-once inbox delivery cannot be guaranteed.

Check the capture inbox before retrying uncertain work. A confirmed retry keeps the delivery identity. A confirmed resend of submitted mail creates a new identity. Both retain attempt history and create an audit event. No automatic resend follows successful submission.

## Sprint 2 editorial provider

Development selects a deterministic mock. The worker receives only a job ID after commit. A unique request ID protects repeated submissions. The mock supports success, malformed output, timeout and failure. Staff can retry failed jobs. Stale source or target changes prevent late results from replacing newer edits. Generated revisions require human review. Unfamiliar phrases may remain in English. No external provider is contacted, and credentials alone cannot activate one.
