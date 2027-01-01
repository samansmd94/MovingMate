# Decision log

| Decision | Status | Rationale |
|---|---|---|
| Modular monolith with seven planned Django apps and an integrations package when needed | Approved for Phase 1 | Keep editorial entities together and isolate transactional lead and notification lifecycles. |
| Locale-prefixed URLs including English, reviewed publication snapshots and explicit fallback links | Proposed in Phase 0 | Stable direct links and predictable editorial changes. |
| Phase 5 atomic quote, attachment metadata and notification intents, with Phase 6 dispatch and recovery | Approved for Phase 1 | Preserve accepted quote submissions during Redis or email failure. |
| General-purpose quote REST endpoint deferred until a concrete consumer exists | Approved for Phase 1 | Server-rendered pages handle navigation and core progressive enhancement. |
| Quote creation, photo creation and chat inactivity anchor retention | Proposed in Phase 0 | Dates can be computed and tested deterministically. |
| 30-day backup expiration, form/API limits and paging defaults | Proposed in Phase 0 | Initial operating values for later load, privacy and restore verification. |

Open decisions include MFA package selection, final provider contracts, competitor review, permissions for live Google reviews, approved localization, business assets and contact details, and privacy review of deletion and backup behavior. Legal review and provider approval are launch gates. Hosting selection and verified pricing belong to Phase 14.

### Phase 1 decisions

- Core and accounts only. Web and PostgreSQL 17 only in Compose. Defer Redis, Celery, scheduler and Mailpit to Phase 6.
- Use AbstractUser with a canonical unique staff username and staff email for future recovery. Leave Django admin unmounted while MFA is pending in Phase 7.
- Published source revisions trigger translation staleness assessment. Unpublished edits leave public snapshots intact. Defer public stale-content and SEO policy to Phase 3.
- Audit orchestration must preserve dependency direction from presentation to domain.
- Approved provisional retention is 12 months for quotes and 90 days each for chats and photos. The 30-day backup expiration remains proposed. Destructive production retention requires business and privacy approval.
- For Phase 5, the proposed file cap is 5,000,000 bytes per photo and ten photos. The aggregate cap was pending at this decision. Phase 5 subsequently set 50,000,000 bytes of original photos and 51,000,000 bytes for the multipart request.

### Phase 1.1 decisions

- Package the PostgreSQL 17 hook in the image as root-owned mode 0644 and use the official entrypoint's sourcing path. Validate required inputs before SQL and transfer passwords to psql through its environment.
- Set the bootstrap identity and database explicitly to postgres. Keep application and test role privileges separate and retain the application-authenticated health check.
- Verify with a unique Compose project and Docker-assigned loopback ports. Preserve the existing partially initialized volume for a separate owner decision.

### Phase 1.2 decisions

- Keep application files root-owned and run tooling as the existing non-root user. Place pytest and Ruff caches in separate subdirectories of an owner-only directory under /tmp, configured in the image.
- Attach the regular development project to postgres_data_v2 and preserve the original and Phase 1.1 verification volumes.

## Cinematic verification correction

The automatic introduction and scroll timeline share the renderer but use separate clocks. The neighbouring house exits laterally during the daylight transition. The headline remains visible longer and the stage checks live viewport bounds before drawing. Local evidence is excluded from Git and Docker build contexts.

On December 27, 2026, the owner accepted milestones A–D for the client demo after all 12 checks passed. Production performance verification remains open.

## Production roadmap review

The December 28, 2026 review preserves the accepted cinematic design and the original production gates. English is the default. Persian uses RTL, Punjabi uses Gurmukhi and Simplified Chinese uses LTR. The four public language codes are `en`, `fa`, `pa` and `zh-hans`. Local development uses disabled or mock providers. The approved monthly operating target remains CAD 50–100.

Historical Phase 3 proposals before owner approval

- Confirm English-prefixed URLs, English as the default alternate, legacy link handling and the first-visit dialog on the bare entry only. Decide preference and dismissal lifetime and whether switching languages with an unfinished quote should prompt before navigation.
- Confirm English as the editorial source, identify human reviewers for each locale and approve the terminology, privacy copy and language-specific typography. Approve any necessary deviation from the frozen design separately.
- Confirm whether stale translations should be withheld until reapproval or remain visible with a warning. Approve explicit English fallback links and the corresponding indexing rules. Unpublished source edits leave approved translations intact.

The owner subsequently authorized Phase 3. Provider activation, production retention and hosting decisions remain later gates.

## Phase 3 owner decisions and implementation

1. Prefix all four public languages, including English.
2. Redirect legacy public GET requests to the equivalent locale. Process legacy quote POST bodies once under the same validation, CSRF and rate limits.
3. Persist the selected or dismissed page language for 365 days. Show the dialog on an unconfigured homepage visit. Explicit URLs win.
4. Preserve unfinished quote fields through a same-origin form POST. The switch renders the form directly without saving a lead.
5. Require qualified human review before publishing AI-assisted drafts.
6. Withhold stale, missing and unapproved pages in publication mode. Offer a clearly labelled English equivalent.
7. Host fonts locally with their licenses.

Engineering choices include English x-default, page-level source revision checks, a shared compiled catalog digest and an English default for historical quote records. Approval metadata remains empty pending review.

## Phase 3.8 contextual localization

The owner selected استیمیت for a moving-cost estimate in Persian. Use دریافت استیمیت رایگان for the customer action and درخواست استیمیت رایگان for a request. The [glossary](TRANSLATION_GLOSSARY.md) guides future CMS and AI drafts. Apply local moving terminology and preserve meaning, consent, placeholders and the distinction between an estimate and a booking. The terminology decision grants no catalog-wide approval.

Use the current page language for dismissal. The English root remains the default without a saved choice. A direct locale controls its own page and only an explicit selection or dismissal updates the preference.

## Phase 3 acceptance decision

On December 28, 2026, the owner accepted Phase 3 and corrective milestone 3.8 for local development after 24/24 acceptance checks and 5/5 corrective retests passed with no observations. Technical verification recorded 56 Django and three motion test passes. The [glossary](TRANSLATION_GLOSSARY.md) remains the contextual terminology reference. Persian terminology approval leaves all three catalogs in draft status until qualified review. Production security, performance, deployment and provider gates remain open. Phase 4 awaits separate authorization.

## Phase 4 public website decisions

Use stable English slugs in each locale and retain the accepted cinematic scene. Card titles open details while quote links remain direct. City chips open local guidance. The contact page uses the quote workflow until verified channels are configured. The checklist uses browser-only checkboxes and native printing. Prices, reviews and articles start empty. Legal drafts and empty editorial pages use noindex. These engineering choices await owner review. Production remains health-only.

## Phase 4.9 decisions

The owner accepted 30/30 original Phase 4 checks, including English and Persian print previews. The additional content work preserves the existing routes, cinematic design, quote flow and English staff interface. Use service-specific questions, local access guidance and a short planning sequence. The original Phase 4.9 decision suppressed unavailable reviews and videos and linked to the checklist. Phase 4.10 supersedes that decision for local development only.

Use a development-only loopback preview for fictional examples. Use native video controls, local assets and deferred loading. Exclude the external demo from canonical and alternate signals. Defer structured data, live Google reviews, analytics and indexing until their later gates. No new dependency or migration was needed.

## Phase 4.10 decisions

The owner rejected Phase 4.9 at 6/20. Use the existing English drafts as the single source for the local reading view. Show three homepage articles and five listing cards. Translate interface text and summaries through gettext. Mark body text as English until reviewed localized articles exist. Use three neutral review layouts with empty aggregates and three illustrated video positions. Disable the profile and playback actions until eligible data exists.

Keep the local preview separate from the published collection. The native server requires loopback. The loopback-bound Compose service explicitly opts in for private bridge traffic with a local host. No forwarded address is used. Retain the original external and production restrictions. Record rendered counts as editorial guidance and defer any live provider or publication decision.

## Phase 4.11 decisions

Phase 4.10 owner review passed 21/24 with three pending and zero failures. Remove both educational sections from the homepage and retain the passages in the editorial backlog. Store translated bodies by locale and stable slug. Keep interface text in gettext and use a labelled English fallback only for missing files. Keep every body in draft status. Use shared logical padding and the existing locale fonts. Explicitly select testing settings for container tests.

## Phase 4 local acceptance decision

December 30, 2026. The owner accepted Phase 4 and the final corrected states of 4.9, 4.10 and 4.11. Preserve the initial rejection and interim results alongside the [final acceptance](ACCEPTANCE_CRITERIA.md#phase-4-final-owner-acceptance). The 7/7 retest resolved the three pending checks. Keep translated articles and catalogs in draft status until qualified review and publication approval.

Retain the separate application and testing roles. Use explicit testing settings for PostgreSQL regressions. Record the three missing staticfiles warnings without suppressing them. Verify collection and WhiteNoise delivery at deployment. Git closure is pending owner execution on `feature/phase-4-public-website`. Phase 5 awaits separate authorization.

## Phase 5 decisions

Use Pillow 13.0.0 for raster verification and metadata-free re-encoding. Existing dependencies lacked image decoders. Track security updates. Use a one-day signed form key, ordered content fingerprints, a browser-session scope and PostgreSQL advisory locks. Keep image staging separate from durable storage. The new private volume is development-only. Require explicit review before destructive retention jobs. The external profile remains photo-free and staff-free.

## Phase 5.10 staff ordering

Keep priority local to the staff dashboard. The existing creation-time and primary-key ordering across both statuses allowed newer Contacted requests to precede New requests. Use an explicit status rank, then descending creation time and descending primary key for ties. Apply this order before limiting results. The owner passed 29/29 Phase 5 checks and reported one ordering observation. The owner accepted the correction on December 31, 2026 with 3/3 checks passed and no further observations. The exact third-row placement was never independently reproduced. The combined 32/32 result completes local Phase 5 acceptance. The owner subsequently completed Git closure at `a28fdce`.

## Sprint 1 decisions

Use periodic database polling to remove broker availability from the quote transaction. Preserve historical intent eligibility by recording the channel at creation. Quarantine uncertain outcomes for human review. Use PyOTP with Fernet, Django password hashing and locally generated QR images to preserve the existing user model without adding registration or admin routes. Use POST for customer search, filtered CSV exports and confirmed notification actions. Require the same verified staff session for each operation.

## Sprint 1.14 closure

The corrected capture-enabled Docker regression with live Redis passed 156/156. The owner accepted 26/26 checks. Record Phases 6 and 7 as technically and functionally complete locally, pending Git closure. Preserve production activation restrictions and require separate authorization for Sprint 2.

## Sprint 2 decisions

Keep the existing staff MFA boundary and shared quote service. Use structured editorial fields and allowlisted Markdown links. Restrict seeded article previews to the existing local preview rules. Keep mock output in draft review, customer video references on a pre-cleared list and photo submissions in the website form. Use a typed key for independently named knowledge and editorial records to prevent collisions with public pages.

## Sprint 2.15 dispatch and conversation decisions

Bind content.generate to the configured Celery application. Dispatch a job identifier after commit on the worker’s celery queue. Keep failed dispatches visible and auditable. Allow three explicit retries for recoverable failures. Invalid responses or stale sources require a fresh request. Keep generated revisions in draft until a human reviews them.

Maintain visible chat messages only in the open page. Store the existing topic, source and timestamp records on the server. Resolve public links from known route keys and eligible revisions, limit each answer to three links and escape all message content. Keep draft previews out of recommendations even in development.

## Sprint 2.16 autonomous verification

The permanent policy in AGENTS.md assigns technical verification to Codex. Use isolated browser fixtures for authentication, CMS, mock AI and quote journeys. Keep human approval for subjective design, linguistic quality, business facts, consent, financial commitments and release decisions. Record technical access blockers separately. Use a fresh application asset version after fixing the retry handler so cached JavaScript cannot hide the correction.


## Sprint 2.17 startup decision

Use Docker Compose as the official local workflow. Generate credentials only for a new checkout. Use one application image and a successful initialization dependency before starting long-running services. Keep the existing named volumes. Import only missing editorial entries and leave publication decisions to reviewers. Derive the browser asset version from the build so the page and nested modules use matching resources. Separate local working-tree verification from the committed GitHub baseline.

## Sprint 2.18 conversation policy

Use normalized, whole-phrase gettext matches for common exchanges after the unsafe-input check and before knowledge lookup. Keep only the previous session topic for context. A short affirmative reply can accept a checklist offer but never submits an estimate. Resolve destinations through the existing public eligibility checks. Preserve the approved design and distinguish the owner’s 3/3 subjective approval from automated verification. Keep live providers disabled.

## Sprint 3 readiness decisions

Keep delivery, providers and public production routes closed. Use a first-party opt-in counter instead of a third-party tracker. Accept only configured campaign labels. Use approved review IDs and private, fingerprinted video files under the existing editorial workflow. Keep dry-run retention as the default. Preserve the existing motion experience, local startup and external-demo isolation. The [verification record](PROJECT_STATUS.md#sprint-3-readiness) covers outstanding release work.
