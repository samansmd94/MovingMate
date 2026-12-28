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
