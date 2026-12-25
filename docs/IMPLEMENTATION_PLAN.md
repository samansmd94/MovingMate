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
