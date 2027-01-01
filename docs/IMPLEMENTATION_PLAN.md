# Implementation plan

Each phase requires separate authorization, regression verification, documentation updates and owner signoff. Dependencies below express handoff requirements.

| Phase | Deliverable and exit gate |
|---|---|
| 0 | Review requirements, architecture, schema, API, threat boundaries, design and verification plan. |
| 1 | Initialize Git and Django, settings, dependency locks, PostgreSQL 17, Docker web and db services, tooling and CI. Establish the normalized-username user model with admin unmounted until MFA is verified. Verify reproducible startup and checks. |
| 2 | Build responsive design system, shared templates and form primitives. Verify focus, contrast and mobile layouts. |
| 3 | Add four-language routing, preference dialog, RTL and editorial translation primitives. Verify locale URLs and fallback. |
| 4 | Build public pages, approved city/service structures, pricing empty state, print checklist and errors. Verify navigation and content accuracy. |
| 5 | Build quote form, private media, autocomplete mock, persistence and reference. Persist the quote, attachment metadata and notification intents within one PostgreSQL transaction. |
| 6 | Introduce Redis, Celery, scheduling and Mailpit. Dispatch, deliver, retry and recover the intents persisted by Phase 5. Verify saved quotes survive dependency outages. |
| 7 | Staff MFA, protected dashboard and photo access, search, notes, exports and audit. Verify denied paths and recovery. |
| 8 | Implement editorial controls, media, blog and translation review. Verify preview isolation and publication rules. |
| 9 | Provider interface, mock article/translation generation and usage controls. Verify review gates. |
| 10 | Chat knowledge, multilingual interface, consent, session isolation and confirmed quotes. Verify fallback and retention dry-run. |
| 11 | Google reviews adapter and empty state. Verify with fixtures and document activation prerequisites. |
| 12 | Complete metadata, localized SEO, URLs, sitemaps and optional analytics. Verify published and private indexing behavior. |
| 13 | Audit security, accessibility, retention and performance. Record measured results and remaining remediation. |
| 14 | Compare hosting costs, obtain deployment approval, stage independently and verify backups, monitoring and live prerequisites. |
| 15 | Complete owner production acceptance and release under explicit approval. |

Phase 5 can be split into form/persistence and attachment/idempotency work. Phase 7 can be split into authentication and operations. Keep each release gate testable before starting its successor.

## Production roadmap reconciliation

The December 28, 2026 review uses main at `97e9dfa`. The [demo acceptance](ACCEPTANCE_CRITERIA.md#cinematic-client-demo) covers the English experience. Each production phase retains its own acceptance gate.

| Phase | Status | Reuse, remaining work and dependencies |
|---|---|---|
| 0 | Implemented and accepted | Requirements and handover approved. Apply the later decisions on notification timing, stale translations and staff access. |
| 1 | Implemented and technically verified | Reuse Django, PostgreSQL, separate settings, locked builds, CI, health and the custom user. Git baseline exists. Owner signoff for formal foundation closure remains open. |
| 2 | Partially implemented | Preserve the accepted design, templates, local fonts, motion, fallbacks and form styles. Finish shared primitives, script coverage and accessibility review. Record competitor review or access limits. Carry the locale-specific checks into Phase 3. |
| 3 | Technically verified and owner-accepted for local development | Routing, preferences, catalogs, RTL, review rules and localized metadata are implemented. The three draft catalogs await qualified review. |
| 4 | Complete and owner-accepted locally | The public site includes both directories, 14 detail pages, business information, FAQ, checklist, five multilingual blog drafts, legal drafts and localized errors. Legal copy, channels, prices and verified reviews require approval before publication. |
| 5 | Complete and owner-accepted locally, committed at `a28fdce` | The localized form, manual addresses, private photos, idempotency, session confirmation and atomic notification intents are implemented. Staff see New first, then Contacted, newest submission first within each group. Provider activation and production notice approval remain separate. |
| 6 | Technically and functionally complete locally, Git closure pending | PostgreSQL outbox, scheduled Celery dispatch, Redis, Mailpit, localized customer mail and independent company delivery. Owner verified live capture and outage recovery. Live sender approval remains pending. |
| 7 | Technically and functionally complete locally, Git closure pending | Password and TOTP, one-time recovery, rate limits, session expiry, protected search, pagination, notes, downloads, CSV, audit and delivery actions. Shared Redis verification passed. |
| 8 | Local implementation under verification | CMS revisions, local preview, media approval and multilingual editorial workflow. |
| 9 | Local implementation under verification | Local mock generation and translation with human review. Live AI requires explicit approval and a budget. |
| 10 | Local implementation under verification | Session-isolated chat and confirmed quote handoff. Retention enforcement remains in Sprint 3. |
| 11 | Blocked for live reviews | Fixtures and an empty public state can proceed locally. Verify business profile, source access, coverage, attribution, display terms, cost and owner approval before activation. |
| 12 | Partially implemented | Reuse server rendering, basic metadata and demo noindex. Complete localized canonicals, alternates, sitemaps, robots, redirects, social metadata and supported structured data after Phases 3, 4 and 8. Analytics awaits ownership, consent and event approval. |
| 13 | Partially implemented | Reuse demo security and browser evidence. Audit permissions, privacy, accessibility and performance across locales. Verify dry runs, holds, deletion and restores. Production retention and real-device measurements remain open. |
| 14 | Deferred until production | Compare actual costs, select hosting with approval, stage separately and verify DNS, TLS, proxy, storage, backups, monitoring and recovery. Target CAD 50–100 monthly excluding development and advertising. |
| 15 | Blocked by release gates | Require production acceptance, legal and business signoff, verified operations, approved integrations and explicit release authorization after Phases 13–14. |

Phase 5 limits uploads to ten photos at 5,000,000 bytes each, 50,000,000 bytes combined and 51,000,000 bytes per multipart request. Decode and verify JPEG, PNG and WebP, limit dimensions, strip metadata, use private keys and recover orphaned files. Persist the quote, metadata and both notification intents together. Keep manual addresses available and defer the general quote REST endpoint until a consumer exists.

Retention remains provisional at 12 months from quote creation, 90 days from photo creation and 90 days from the last chat message or empty conversation creation. The proposed backup expiry is 30 days. Require privacy and business approval for destructive jobs, including treatment of related records, legal holds and reapplying deletions after restore.

## Phase 3 implementation plan

**Pending authorization.** Start with the existing public homepage, quote form and confirmation. Keep the approved scene, camera, models, timings, brand, customer identifiers and security boundaries. Use local fixtures and disabled providers.

1. **Routing and locale resolution.** Configure Django `LANGUAGES`, `LOCALE_PATHS`, gettext catalogs and `LocaleMiddleware` after sessions and before common middleware. Use a shared public URL module with `i18n_patterns` in root URL configurations. Prefix English too. Use `/en/`, `/fa/`, `/pa/` and `/zh-hans/` with equivalent `quote/` and `quote/received/` paths. Keep stable route names and slugs. Keep health, staff, static files and future APIs outside localized public patterns. Keep staff English and external-demo routes restricted. The production URL configuration currently exposes health only. Test public routing locally before authorizing production exposure.
2. **Entry and preferences.** Direct locale URLs take precedence. At the bare root use an explicit saved choice, then English. Avoid IP and browser-language redirects. Use a centered, dismissible first-visit dialog on any public homepage without a saved preference, with keyboard focus management, Escape, focus return and a usable page without JavaScript. Keep the header selector accessible on mobile and desktop. Use an allowlisted, CSRF-protected language change with a same-origin return path and a persistent language cookie. Remember dismissal by saving the current locale. Preserve the current page and section anchor, avoid replaying a POST and keep crawlers able to follow ordinary links. Test legacy unprefixed quote and confirmation links and preserve session access.
3. **Translate the current interface.** Extract template and Python strings, including service and city names, FAQs, journey copy, metadata, accessibility labels, privacy notices, demo warnings, error states and confirmation. Supply translated Pause, Play and Replay labels to JavaScript through escaped template data. Replace hardcoded home anchors with localized route reversal. Translate field labels, required, phone, email, date, consent and database errors. Preserve invalid input and ISO date submission, Vancouver business dates, normalized phones and reference formats. Compile and check reviewed catalogs offline. Phase 5 records the submission locale for Phase 6 emails.
4. **Direction and fonts.** Set HTML language and direction from the active locale. Use RTL only for Persian. Keep phone numbers, emails, dates and references legible with bidirectional isolation. Use logical CSS and check wrapping, focus order and touch targets. Preserve Plus Jakarta Sans and Inter for English. Evaluate licensed local Vazirmatn, Gurmukhi and Simplified Chinese fonts with script-specific loading and tested fallbacks. Check font payloads and layout shifts. Adapt the carousel's left-to-right scroll calculations, arrow keys and dragging for RTL. Check chapter labels, mobile layout, static fallback and reduced motion without changing 3D choreography.
5. **Publication and SEO.** Define shared rules for domain-owned translations with locale, source revision, translation revision and draft, approved or stale state. Bind human approval to a published source revision. Draft source edits leave approved translations live. Publishing a changed source triggers staleness review. Future AI output enters as a draft. Use an explicit English link for missing content. Proposed stale policy holds outdated pages from indexing and public display until reapproved. Keep truthful language labels and avoid silent mixed-language publication. Generate self-canonicals and reciprocal hreflang only for available approved equivalents, with English as proposed `x-default`. Keep private pages and demos out of indexing. Phase 8 supplies editing and review interfaces, Phase 9 supplies draft providers and Phase 12 completes sitemaps.
6. **Verification and handoff.** Run the [Phase 3 acceptance checks](ACCEPTANCE_CRITERIA.md#phase-3-planned-acceptance) with realistic translated content. Record translation coverage, exceptions, browser evidence and owner signoff before moving to Phase 4. Keep language-specific layout changes scoped to the affected locale.

## Phase 3 implementation outcome

The owner accepted the public routes, selectors, localized cinematic interface, quote switching, RTL typography, publication controls and integrated checks for local development on December 28, 2026. The implementation uses one shared set of templates and one quote model. Preserve the accepted animation assets. Phase 3.8 closed with 24/24 acceptance and 5/5 corrective retests. At that checkpoint, Phase 4 public pages awaited owner authorization. Apply the same review gate to new content. Phase 8 adds structured database translations with separate draft and published revisions. Phase 9 may supply draft suggestions subject to the same human approval boundary.

## Phase 4 delivery

The 27 public content destinations comprise home, quote, two directories, 14 detail pages and nine additional editorial pages. Confirmation is session-bound. The blog has an article route and no published posts. Phase 5 followed with advanced quote handling and private attachments. Retain the existing shared workflow and locale field.

## Phase 4 corrective handoff

The accepted Phase 4 baseline now has expanded guides, new homepage sections, local trust previews, 15 editorial briefs and five unpublished drafts. Phase 4.9 failed at 6/20. Phase 4.10 initially passed 21/24. Phase 4.11 resolved all three pending checks with a 7/7 corrective retest, bringing Phase 4.10 to 24/24. The owner accepted Phase 4 locally on December 30, 2026 after Docker and PostgreSQL verification. Git closure remains owner-local. Phase 5 was subsequently authorized. The owner verified the containers and passed 29/29 checks. The Phase 5.10 ordering retest passed 3/3, bringing combined acceptance to 32/32. All nine milestones are complete. The final native suite passed 133 tests. Phase 5 Git closure was completed at `a28fdce`. Sprint 1 combines Phases 6 and 7. Phase 8 owns CMS publication and media, Phase 11 owns provider verification and Phase 12 owns sitemap and indexing policy.

## Production acceleration

The approximately 14-day launch target depends on release gates and owner approvals. Sprint 1 is closed. Sprint 2 is authorized. Sprints 3 and 4 need separate authorization.

| Sprint | Original phases | Scope and gate |
|---|---|---|
| 1 | 6–7 | Business operations. Owner accepted 26/26. Native and Docker PostgreSQL each passed 156/156. Motion passed 3/3. Both phases closed at `7589461`. |
| 2 | 8–10 | CMS, mock AI content and chat. Owner acceptance remains pending. |
| 3 | 11–13 | Marketing, reviews, SEO, privacy, retention, accessibility, security and performance verification. |
| 4 | 14–15 | Deployment rehearsal, restore checks and launch only after explicit release approval. |

## Sprint 3 and release boundaries

Sprint 2 closed at 91d0cb9. Sprint 3 covers Phases 11–13. The [readiness record](PROJECT_STATUS.md#sprint-3-readiness) tracks verification and the [owner decisions](ACCEPTANCE_CRITERIA.md#sprint-3-owner-decisions) precede release. Sprint 4 covers Phases 14–15 and requires separate authorization. The approved planning target remains CAD 50–100 per month. This is an estimate and no service has been purchased.
