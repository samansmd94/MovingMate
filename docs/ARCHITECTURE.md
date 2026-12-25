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
