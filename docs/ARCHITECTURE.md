# Architecture

Use a modular Django monolith. Django templates render complete public pages and forms. Tailwind supplies styles, HTMX enhances selected forms and lists, and Alpine or vanilla JS handles isolated interactive controls. Use DRF for browser interactions that require JSON. Config has separate development, testing and production settings. Use Python 3.13, Django 5.2 LTS, PostgreSQL 17, Redis, Celery and the approved frontend/tooling stack. Resolve foundation dependencies in Phase 1. Only core and accounts are installed in Phase 1. Its Compose services are web and PostgreSQL. Redis, Celery, scheduling and Mailpit start in Phase 6.

| Django app | Ownership |
|---|---|
| core | Site settings, shared views, localized routing and common template components |
| accounts | Custom staff user, MFA integration, permission checks |
| content | Services, areas, homepage, FAQ, estimates, legal pages, checklist, editorial translations, media and blog |
| quotes | Quote service, attachments, notes and idempotency |
| notifications | Durable email outbox, delivery attempts and dispatch |
| dashboard | Staff views, reporting, export and audit |
| chatbot | Approved knowledge, conversation records and structured form handoff |

Keep provider adapters in an integrations package. Keep translations within their owning domains, with shared revision rules. Keep views, forms and serializers at the boundary, and use domain services for quote submission, publication and retention. Use locale-prefixed URLs including English, stable slugs, UTC timestamps, and America/Vancouver business dates.

The quote form can submit a normal HTML POST with redirect to a session-bound confirmation. The chatbot calls the same quote service after explicit confirmation. Validate and normalize images before opening the quote transaction, stage private bytes under generated keys, insert quote, attachments and outbox together, and sweep unreferenced staged keys after a grace period. A periodic database scan makes delivery recoverable when Redis is unavailable. Use stable delivery IDs and provider deduplication where available. SMTP can duplicate delivery after an ambiguous acknowledgement.

## Localization and publication

Store each locale independently. Bind approval to a published source revision. Unpublished source edits leave currently published translations intact. Publishing a changed source revision triggers translation staleness evaluation. Final stale-translation public presentation and SEO rules remain pending until Phase 3. Honor direct locale links, then stored preference at the entry point. The first-visit dialog is dismissible and does not redirect crawlers.

## Phase boundaries and audit dependency

Phase 5 saves the quote, attachment metadata and notification intents atomically. Phase 6 adds dispatch, delivery, retries and recovery. Website and chatbot handlers share the future quote service. Business domain services must not import dashboard presentation modules. Route audit writes through an application-level interface or the workflow coordinator.

## Phase 3 localization and publication

Django i18n_patterns and PublicLocaleMiddleware resolve explicit prefixes before saved preferences. The root defaults to English. Unsupported prefixes return 404. Staff, health and static routes are unprefixed. The selector accepts a supported locale and a named page only. Legacy GET redirects preserve ref and selected campaign keys. An unconfigured visitor sees the dialog on any public homepage, including direct links. The active URL supplies the initial selection. Dismissal saves the current locale even when a different radio is highlighted. The single preference cookie lasts 365 days.

English source strings use gettext, lazy labels, plural forms and shared template tags. Playback controls read escaped localized data attributes. The canonical public homepage and reciprocal hreflang links use eligible locales only. English is x-default. Quote, confirmation, drafts and external-demo pages use noindex.

The review registry in locale/reviews.json stores metadata only. For each locale and page, record the real reviewer, approved_at, source and catalog digests after qualified human review. Compute the source with apps.core.publication.revision over the ordered SHARED and SOURCES[page] paths rooted at BASE_DIR. Compute catalog with revision over the compiled django.mo path. A changed page or shared source invalidates the corresponding approvals. A changed catalog conservatively invalidates all its page approvals. A missing catalog, absent review or stale digest withholds the page in publication mode and offers an English equivalent. Development and the fictional demo permit drafts. Production currently exposes health only.

Future CMS translations will use language-specific records with published source revisions, independent draft editing and review. Only publication of a changed source revision should trigger CMS staleness.

## Phase 4 public content

The public URL configuration supports services/, service-areas/, about/, contact/, pricing/, reviews/, faq/, moving-checklist/, blog/, privacy/ and terms/ under each language prefix. Services and cities use stable detail slugs. Blog articles require an explicitly published entry. Unknown slugs return 404. The production URL configuration remains health-only.

The Page registry in apps/core/pages.py combines the existing service and city data with editorial copy. Shared templates under templates/public/ render the page, breadcrumbs, illustrations, related links and business sections. The homepage and FAQ share question data in apps/core/content.py. The language selector resolves allowlisted page identities and retains the detail slug. Publication checks bind the shared sources and compiled catalog to review records. Index signals exclude drafts, legal pages, empty blog and reviews, transactions and external-demo content.

Configure approved business channels in apps/core/company.py using an E.164 North American phone, email and HTTPS links on the supported social domains. Empty channels are omitted. Future approved CAD ranges use label, low and high values. Verified reviews use text and source. No provider is connected. Phase 8 can replace code-managed records with published CMS revisions while retaining route identities and publication checks.

## Phase 4.9 presentation boundaries

The service and city guides in apps/core/guides.py extend the existing page registry. Shared templates render the guide, question, related links and estimate CTA. Published listings use the approved collection. Phase 4.10 adds a separate local draft listing. An empty collection links to the checklist. Internal editorial files are excluded from Docker builds. Future CMS imports must retain the review and publication boundary.

The trust module validates approved review sets and eligible videos before rendering. Selected five-star sets require a full profile URL and an explicit selection label. Provider-supplied overall rating and count are independent of selected entries. Phase 11 must verify permitted API access, filtering, storage, cache duration, attribution and profile links. The current implementation does not request or store provider data.

The development preview is mounted only with DEBUG on the local URL configuration and requires loopback access. It uses a labelled sample and an illustration. The production URL configuration remains health-only. Only approved, current, indexable equivalents receive self-canonicals and reciprocal alternates. External demo pages suppress both signals.

## Phase 4.10 development content

The shared landing template reads service and city guidance from apps/core/landing.py. The local editorial registry maps five known slugs to Markdown drafts. The reader renders plain paragraphs, headings and lists with Django escaping. Related links use named localized routes. A request cannot choose a filesystem path. The draft listing and homepage are separate from approved publication. The development homepage, blog and draft articles use noindex and omit canonical and alternate links. The external URL configuration cannot enable the local preview. Production remains health-only.

## Phase 4.11 article localization

English documents stay at docs/editorial/<slug>.md. The fa, pa and zh-hans subdirectories contain body-only Markdown using the same slug. The reader validates the draft and locale before opening a file. It omits the English source title and internal note. Gettext supplies the page title, summary and navigation. Only known internal destinations become links through Django URL reversing. Other link labels remain text. Shared templates escape all content. A missing localized file triggers a labelled English body with its own direction. Docker copies the drafts and excludes BRIEFS.md.

## Phase 5 quote boundary

The quote view handles locale switches, validation and confirmation. A switch posts the unfinished fields directly to the target locale and requires file reselection. The form remains usable without JavaScript. The browser enhancement displays selected names as text, allows removal and disables repeated clicks. The session-bound confirmation exposes the short reference only.

The shared submission service accepts validated fields and files. Decode and stage photos before opening a durable transaction. Serialize equivalent requests with a PostgreSQL transaction advisory lock, then check the unique submission key. Persist the quote, key, attachment metadata and two pending intents together. Final private writes precede commit. Failed writes and rollbacks trigger compensation. An ambiguous commit leaves files for reconciliation. The future chatbot can call this service after explicit confirmation and its own authorization checks.

The notifications app references quotes by foreign key. Its writer persists logical intents only. Phase 6 owns dispatch, retries and recovery. No provider, email or worker runs in Phase 5.

## Sprint 1 operations

The quote transaction still saves the quote, attachment metadata and exactly two intents together. No broker call occurs in the HTTP request. One Celery Beat scheduler sends an argument-free sweep every 15 seconds. Workers read committed work from PostgreSQL, acquire short row locks with SKIP LOCKED and release them before rendering or contacting SMTP. A lost task costs a polling interval. Redis holds transient tasks and shared authentication counters.

The dashboard consumes the notification service and records audit actions through accounts. All staff data uses the same MFA guard. Search and exports use POST to keep customer identifiers out of URLs. The query ranks New before Contacted, then original submission time and primary key descending before pagination. Aggregates, existence checks and related-object prefetches avoid a query per row. The default page size is 25.

## Sprint 2 content and assistance

The local CMS imports stable page, service, area, FAQ, checklist, company, homepage and article identities. Run `python manage.py import_content` after migrations. It inserts missing entries and leaves existing revisions intact. The original source files support bootstrap and the restricted demo. The local portal saves separate revisions. Review, approve and publish are distinct staff actions. Publishing an English change invalidates translations tied to earlier sources. Unpublished edits leave the current snapshot intact.

The assistant reads eligible snapshots and uses deterministic topic matching. It cannot invoke arbitrary tools. An explicit review and confirmation use the shared quote validator, idempotency service and transactional outbox. The dashboard identifies the origin.

## Sprint 3 publication and measurement

One request-scoped catalog supplies the public views and SEO eligibility. Reviewed CMS revisions require a current English source. Static interface approvals use the gettext digest registry. Articles also require eligible service and city destinations for indexing. The local preview remains isolated. The external demo excludes staff, analytics and video routes.

Public conversions register after the new quote transaction commits. Replays return the existing quote before registering the callback. The browser can submit only approved interaction names. Redis counters use a keyed digest of the connected peer. The existing application image, initialization order and private volumes remain in place.
