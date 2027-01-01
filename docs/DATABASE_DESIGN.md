# Database design

Use bigint internal primary keys, timezone-aware timestamps, UUID public identifiers where exposure is necessary, and explicit deletion policies. Names below are proposed.

| Entity | Relationships, constraints and access paths |
|---|---|
| User | Phase 1 uses an AbstractUser subclass before the first migration. The canonical staff identifier is a case-normalized username with database-enforced uniqueness. Staff email is available for future verified recovery. Deactivate former employees, preserve audit history. |
| SiteSettings, HomepageSection | Singleton settings row, unique section key, ordered enabled sections. |
| Service, ServiceArea, FAQ, PricingEstimate, EditorialPage | Stable unique slug per routable type. Draft and published revision pointers. Publication and display order indexes. Estimate min ≥ 0, max ≥ min, decimal CAD and approved unit. |
| Domain translation tables | FK to owning record, unique parent/locale/revision, reviewed source revision and draft/approved/stale state. Cascade with content. |
| BlogCategory, BlogArticle | Unique slugs, category relationships, publication timestamp and status index. Block deletion of media referenced by live content. |
| MediaAsset | Generated storage key unique, attribution and localized alt text. Public editorial media in a separate store from private attachments. |
| QuoteRequest | Unique opaque public reference and idempotency key scoped to session, request fingerprint, four required fields, optional addresses/details, locale, source and acknowledgment version/time. Status NEW or CONTACTED. Contacted timestamp required only for CONTACTED. Index creation date, status plus date, and lead source plus date. |
| QuoteAttachment | FK quote, unique private object key, media type, byte count and creation date. Index retention cutoff. |
| QuoteNote | FK quote and nullable staff author. Index quote/date. |
| NotificationDelivery, NotificationAttempt | FK quote, unique quote/delivery type, due-state index, lease and stable message ID. Attempts unique per delivery/attempt number. Sanitize failures. |
| KnowledgeEntry and translations | Reuse editorial revision model. Query approved enabled entries by locale. |
| ChatConversation, ChatMessage | Session-bound opaque conversation ID, notice version and expiry timestamp. Messages ordered by per-conversation sequence. Cascade on conversation expiry. |
| AIUsageRecord | Provider, feature, outcome, time and units without prompt or personal contact fields. Index date/feature for budget checks. |
| ReviewIntegrationState | Singleton activation metadata and provider configuration reference. Persist provider payload only when approved by applicable terms. |
| AuditEvent | Immutable action, nullable actor, timestamp, minimal target reference and outcome. Index action/time. Avoid quote details and redact target references where required by retention. |

Use atomic transactions for quote creation, content approval, status changes with audit, and retry scheduling. Enforce idempotency at the database boundary. Use row locks or short leases for worker claims and retention tasks. Expire quote notes and delivery attempts with the quote. Keep attachment deletion recoverable with an idempotent purge job until the private object deletion succeeds.

## Phase 3 quote locale

Migration quotes.0003_submission_language adds a seven-character submission_language with an English default. Existing quotes retain their internal UUIDs, customer references, details, statuses and timestamps. Successful submissions store the active locale for future notifications. Switching languages creates no quote. The confirmation lookup stays session-bound and the staff interface remains English.

## Phase 5 additive schema

quotes.0004_submission_quoteattachment creates Submission and QuoteAttachment. notifications.0001_initial depends on it and creates NotificationIntent. No historical quote is rewritten or assigned new consent, files or intents. New submissions record demo-v2 and the acknowledgement time. The existing UUID, MM reference collision logic and status constraints remain in place.

Submission has a keyed SHA-256 digest as primary key, a keyed payload digest, an indexed expiry and one unique quote FK with cascade. The signed form token expires 24 hours after issue. The stored key expires 24 hours after acceptance. A fresh form permits an independent request. The digest includes normalized fields, locale and ordered original image hashes. Filename and declared MIME type are ignored. Reusing an accepted key with a different valid payload yields 409.

Attachment UUIDs and private storage UUIDs are independent. The storage key is unique. The quote FK is indexed and protects the quote from deletion while attachments remain. Size and JPEG type have database checks. Creation and indexed expiry support later retention. Notification intents have an indexed quote FK with cascade, a unique quote/kind pair, a kind check and a state/creation index. Customer locale follows the submission. Staff uses English.

## Sprint 1 additive migrations

- `accounts.0002_auditevent_stafffactor_recoverycode` adds one encrypted factor per user, a generation identifier, the last accepted time step, hashed single-use recovery codes and minimal audit records.
- `dashboard.0001_initial` adds quote-linked notes with author and creation time. The note index supports chronological retrieval.
- `notifications.0002_delivery_lifecycle` retains quote/kind uniqueness. It adds channel, delivery identity, state, lease, attempt counters, due and submission times, failure classification and indexed lookup. Attempt numbers are unique per intent. Constraints couple processing to a lease, retry to a due time and submission to an acceptance timestamp.

Historical intents default to disabled with no delivery identity or attempts. The migration creates no retroactive work. Attempts and notes follow the quote. Retention for audit records, backups and physical media requires separate approval.

## Sprint 2

The additive migrations are `quotes.0005_quoterequest_origin`, `content.0001_initial`, `content.0002_editorial_video` and `chatbot.0001_initial`. Historical quotes default to website. Content entries use unique kind and slug pairs. Revisions link translations to the English source and enforce one published revision per locale. The initial local import created 45 entries and 180 revisions, including 20 article drafts. A second pass added zero records.

Jobs link request UUID, actor, inputs, state and draft result. Conversation records have random session-bound keys, an expiry and an optional quote link. Turns retain topic and source references. Editorial image bytes stay separate from private quote attachments.

## Sprint 3 additive changes

The core initial migration adds DailyEvent with one aggregate row per day, event and approved campaign label. It stores no customer or session identifier. Quote migration 0006 adds the optional campaign label and hold flags for quotes and photos. Chatbot migration 0002 adds the conversation hold flag. Existing rows default to empty attribution and no hold. Review existing legal exceptions before enabling deletion.

Retention skips held records and related records, outstanding transport work and quotes with remaining photos. Cleanup removes eligible relational data in a bounded transaction. Private file removal runs after commit. A storage failure requires orphan reconciliation. Audit events contain a numeric case reference and action, with the legal register kept separately.
