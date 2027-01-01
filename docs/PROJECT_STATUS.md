# Project status

Phase 0 and its handover were accepted. See [Sprint 2 recovery](#sprint-2-recovery) for the current checkpoint and the [production roadmap review](#production-roadmap-review) for the longer plan. The earlier sections record historical verification results.

## Foundation

- Django modular monolith with the core and accounts apps, a process-liveness endpoint, and separated development, testing and production settings.
- PostgreSQL 17 development database, a dedicated application role, and a dedicated local test role. The initial accounts migration defines the user, Django permissions, canonical username check and uniqueness.
- A locked Tailwind CLI build and a GitHub Actions foundation. Provider clients, public pages, staff login, admin routes, and phase 2 work are absent.
- Canonical username storage is ASCII after NFKC plus lowercase normalization. The database rejects noncanonical direct writes and enforces uniqueness. This staff identifier decision does not restrict public content or display names.

## Selected versions

Python 3.13.18 was used with uv 0.13.9. The Python lock selects Django 5.2.20, Django REST Framework 3.18.3, psycopg and psycopg-binary 3.3.10, pytest 9.2.0, pytest-django 4.14.0, and Ruff 0.17.7. Django stays within its approved LTS family, psycopg's binary wheel simplifies reproducible local installs, and the dev tools support the selected Python release. Node 24.22.3 and npm 11.19.1 built Tailwind CSS and its CLI at 4.3.5. Compose targets PostgreSQL 17. An upstream PostgreSQL 17.12 binary was built in temporary storage as a verification fallback, but no server could be initialized in this environment.

## Verification

- Passed: `uv lock --check`, `uv sync --locked`, `npm ci --offline --cache /tmp/movemate-npm-offline`, `npm run build`, Ruff lint and formatting, and `docker compose config --quiet`. npm registry access failed during the online attempt. Cached registry data provided the lock and verified install.
- Passed: Django development system check, 14 of 18 tests in the database-free test subset, and production-shaped settings validation. Deployment checks reported HSTS subdomain and preload warnings W005 and W021, deferred until Phase 14 confirms DNS ownership and HTTPS coverage.
- Blocked: `git init -b main` could not write .git under the current workspace permissions. Docker daemon socket was unavailable and the image build also could not update Docker's builder state.
- Partial: `python manage.py makemigrations --check --dry-run` reported no model changes. Django could not check the applied PostgreSQL history.
- Blocked: PostgreSQL health, migration execution, four account tests and real HTTP startup. Native PostgreSQL 17.12 hit `shmget: Operation not permitted` during `initdb`. The app database was unavailable at 127.0.0.1:55432. The Django test client verified the liveness response.
- GitHub Actions YAML was parsed locally. No hosted run occurred.

See the README for owner-local startup and verification. Keep the existing volume when stopping Compose. Phase 1 records no commits, remote or tags.

## Phase 1.1 PostgreSQL initialization correction

Owner-local Phase 1 results confirmed Git on main with no commits, Docker Engine 29.8.0, Compose 5.5.1, a successful web image build with locked dependencies and Tailwind, and PostgreSQL 17.12 listening. The database remained unhealthy after the original bind-mounted hook failed with a bad interpreter permission error. The cluster was already present when PostgreSQL restarted, so it skipped the hook and the application role was absent.

Phase 1.1 packages the bootstrap hook in the PostgreSQL 17 image and explicitly sets the bootstrap role and database to postgres. The authenticated application check and role isolation are preserved. The original volume was not changed. See the deployment document for isolated verification and later recovery options.

Current session checks passed for shell syntax and LF, missing configuration and reserved role rejection, Compose configuration, Ruff, Django system checks, and 14 database-independent tests with four database tests deselected. The Docker daemon socket denied access and the image build failed to write Docker builder state. Fresh initialization, database privileges, authenticated SQL and health, migrations, and the full PostgreSQL-backed suite remain pending in the corrected environment. Phase 1 is open and Phase 2 has not started.

## Phase 1.2 development stabilization

Owner-local verification in `movemate-phase11-20261212150232-19692` superseded the Phase 1.1 runtime blockers. Both images built and PostgreSQL 17.12 initialized using the packaged hook. Authenticated database health passed in 5.6 seconds. TCP authentication worked for both roles. The application role owned the database and had no superuser, CREATEDB or CREATEROLE privileges. The test role had CREATEDB, had neither superuser nor CREATEROLE privileges, and could not connect to the application database. Django checks passed, all 16 migrations applied, and migration consistency reported no changes. All 18 tests passed in 1.40 seconds with no failures, errors or skips. Web and database health passed and HTTP returned `{"status":"ok"}`. Both prior volumes were retained.

The owner run exposed pytest and Ruff cache writes to root-owned /app. Phase 1.2 creates a private writable cache directory in the web image and keeps the existing non-root user. Compose now selects postgres_data_v2 for regular development.

Current-session Compose validation and resolved volume and port checks passed. Native uv lock and sync, npm ci, Tailwind build, Django system check and Ruff lint and format passed. Using the equivalent temporary cache settings natively, both Ruff checks and 14 database-independent tests passed, with four database tests deselected and no pytest cache warning. Docker daemon access was denied and the build could not write Docker builder state. Rebuilt image permissions, regular database initialization and health, migrations, all container tests, container Ruff, and live HTTP remain to be verified using the deployment procedure. Phase 1 remains open.

## Phase 1 acceptance and demo sprint

Owner verification on December 25, 2026 confirmed both image builds, PostgreSQL 17.12 on movingmate_postgres_data_v2, database health in 5.8 seconds, all 16 migrations, clean migration consistency, Django checks, 18 tests in 1.45 seconds without cache warnings, container and native Ruff, native locked uv installation, npm ci, Tailwind build, zero reported npm vulnerabilities, both healthy services and HTTP health. Compose stopped with volumes preserved. The original movingmate_postgres_data was present. The isolated Phase 1.1 volume was absent from the latest filtered listing and its current status is unknown. uv recreated the environment after its interpreter path expired. npm warned about @parcel/watcher install scripts. Local Unix-socket trust is a development observation only. Phase 1 is technically verified. Formal closure and the first Git commit remain pending.

The owner authorized an accelerated local demo using selected later features. The production roadmap remains in force. Milestone A adds the responsive homepage, original illustration, navigation and quote destination. Tailwind and native HTTP response checks passed.

Milestone B adds a validated quote form, UUID references, a session-bound confirmation and the initial quotes migration. Native form rendering and invalid submission passed. PostgreSQL execution is pending.

### Demo recovery checkpoint

Milestones A–C are ready for a local walkthrough. The existing quotes migration applied on PostgreSQL. The staff dashboard supports counts, filtering, details and status changes. Password-only login is limited to development and testing. Production requires MFA and excludes the demo routes. Use fictional information only. The native PostgreSQL suite passed all 22 tests, including quote confirmation, access controls and the status transition. Django checks, migration consistency, Ruff lint and formatting, Tailwind and native HTTP smoke checks passed. Docker socket access was denied during recovery. Additional public pages, optional features and production work remain pending.

Run the following from the repository root with Docker Desktop running. Create the staff account once and enter a password at the prompts.

```bash
docker compose up -d --wait db
docker compose run --rm --build web python manage.py migrate --noinput
docker compose run --rm web python manage.py create_demo_staff demo_staff
docker compose up -d --wait web
```

Open http://127.0.0.1:8000/quote/ and submit fictional details with a future date. Sign in at http://127.0.0.1:8000/staff/login/ and open the matching reference at http://127.0.0.1:8000/staff/. Select Contacted and save.

### Final local demo corrections

Django served the versioned MoveMate SVG favicon with HTTP 200. PostgreSQL migration quotes.0002_customer_reference preserved all three existing quotes and backfilled unique references. Confirmation, dashboard and detail display the short code. Session binding and UUID routing remain in effect. The existing phone validator passed Canadian and US normalization and invalid-input checks. All 31 tests passed, with 13 focused demo tests rerun after import cleanup. Django checks, migration consistency, Ruff lint and formatting passed. Rebuild the web image and migrate before using Compose. External sharing remains deferred.

### Temporary external client demo

External settings require the exact Quick Tunnel hostname and independent demo credentials. Use the isolated database on loopback port 55433. All 18 migrations applied with zero initial users and quotes. The local Gunicorn check added one fictional verification quote. The public routes, WhiteNoise assets, session confirmation, secure cookies, CSRF, host and proxy checks, staff and admin exclusion, and rolling 30-attempt hourly limit passed. All 41 tests passed. Django checks, migration consistency, Tailwind, Ruff lint and formatting passed. The limit resets on worker restart. The public tunnel awaits owner launch.

Start the database from the project root and run the tunnel in the foreground.

```bash
docker compose --env-file .env.demo -p movingmate-external -f compose.demo.yaml up -d --wait db
cloudflared tunnel --url http://127.0.0.1:8001
```

In a second terminal at the project root, enter the generated hostname without the scheme or slash. Use one worker and keep the application on loopback. The local dashboard continues to use port 8000 and its separate database.

```bash
(
  set -e
  set -a
  source .env.demo
  set +a
  printf 'Quick Tunnel hostname: '
  read -r DEMO_HOSTNAME
  export DEMO_HOSTNAME
  exec .venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8001 --workers 1 --forwarded-allow-ips='' --preload
)
```

Verify the HTTPS homepage and restricted paths before sharing. Use fictional information only. Stop the tunnel with Ctrl+C, then stop Gunicorn with Ctrl+C. Stop the isolated database with the same Compose options and the stop db command.

## Cinematic redesign

The feature branch builds on the external-demo checkpoint c854eef. The authorized redesign covers the hero, six scroll chapters, carousel, service areas, supporting sections and quote presentation. The existing production roadmap remains open.

The local build, 41 Django tests, two deterministic scene tests, Django checks, migration consistency, Ruff lint and formatting passed. The browser review covered 1440 × 900, 1280 × 720, 768 × 1024, 390 × 844 and 320 × 680. Checked scroll reversal, fast scrolling, resizing, skip navigation, carousel buttons, keyboard and mouse dragging. Simulated reduced motion, unavailable WebGL and context loss produced the illustrated fallback. The 390 px test frame showed no horizontal overflow, zero observed layout shift and zero offscreen draws during the sampled interval. These are local observations. Physical touch, Lighthouse, field Core Web Vitals and sustained GPU performance remain unmeasured.

The motion modules total about 192 KB gzip and the existing hero poster is 2.7 KB. External-demo static collection and WhiteNoise requests passed with staff and admin returning 404. The public tunnel remains inactive. See the design system and README for implementation and launch details.

## Cinematic verification checkpoint

The local Django homepage rendered the automatic hero, six reversible chapters and service carousel. The browser review included a 1280 × 720 desktop and a 390 × 844 phone viewport. The normal page logged no errors or warnings. Simulated reduced motion, unavailable WebGL and deliberate context loss produced the illustrated layout with all six chapters. Services navigation and quote access worked. The missing-context test produced the expected Three.js diagnostic.

The first fast-scroll probe detected a late draw. After the viewport guard, both sizes recorded zero offscreen draws and zero horizontal overflow. The desktop sample recorded 143 opening intervals with median 33.3 ms and p95 34.2 ms. The phone viewport recorded 157 intervals with median 33.3 ms and p95 34.5 ms. Observed layout shift was 0.00018 and 0.00089 respectively. These are local browser observations of WebGL draw timing and layout shifts. Physical devices, GPU memory, Lighthouse and field metrics remain unmeasured.

The motion modules total 756,843 bytes, or 193,485 bytes with per-file gzip. The CSS is 25,283 bytes, the fonts total 73,028 bytes and the hero poster is 2,687 bytes. Twelve screenshots and a 16.25-second, 12 fps browser-frame recording are stored locally in .motion-evidence. The temporary verification pages were removed.

The frontend build, 41 Django tests, three motion tests, Django checks, migration consistency, Ruff lint and formatting and Git whitespace checks passed. The sandbox blocked writes to the default uv cache. The existing virtual environment ran the Python checks directly.

## Cinematic client demo accepted

On December 27, 2026, the owner confirmed **12 of 12 checks passed** on `feature/3d-motion-experience` against baseline `c854eef`. Milestones A–D are complete and accepted for the client demo. The [acceptance record](ACCEPTANCE_CRITERIA.md#cinematic-client-demo) lists each result. Production performance measurements remain open for physical devices, GPU memory, Lighthouse and field Core Web Vitals.

## Production roadmap review

On December 28, 2026, the clean starting tree on `main` matched local `origin/main` at `97e9dfa`. The Phase 1 technical checks and initial commit are complete. Formal foundation closure remains an owner decision. The English client demo is accepted. Production settings currently expose only the health endpoint. Local password-only staff access remains a demo exception pending MFA.

Previous verification recorded 41 passing Django tests and three motion tests. The external demo served the fictional quote confirmation over HTTPS. After a reload, both compressed Three.js modules matched the local build and the browser rendered all six chapters. First-visit tunnel reliability remains unresolved. Production Lighthouse, physical-device performance, GPU memory reclamation and field Core Web Vitals remain outstanding.

The [reconciled roadmap and Phase 3 plan](IMPLEMENTATION_PLAN.md#production-roadmap-reconciliation) identify reusable features and remaining gates. At that checkpoint, Phase 3 awaited explicit authorization. This review used existing test evidence and targeted inspection.

## Phase 3 recovery checkpoint

December 28, 2026. Milestones 3.1–3.7 are implemented for local review. Owner acceptance and qualified human translation review remain open. The working tree includes the original reconciliation and Phase 3 changes on main at 97e9dfa. Git metadata was read-only. The documentation checkpoint and feature branch require owner-local Git access.

The earlier development migration preserved all four existing quote records. The recovered public route test passed. The browser review exposed an untranslated phone label and a Persian headline overlapping the moon. Both were corrected and rechecked. Legacy and localized quote submissions now share the same external-demo rate limit.

Django reported 52 passing tests and zero failures. All three motion tests passed. Django checks, migration consistency, Ruff lint and formatting, frontend build, gettext validation, static collection and Git whitespace checks passed. GNU msgfmt flagged absent translator, revision date and team metadata on the drafts. npm warned about its environment proxy setting. The external-demo test client served localized pages, motion and fonts with noindex. Staff and admin paths returned 404. No tunnel was activated.

Production remains health-only. Intermittent Cloudflare first visits, physical-device performance, Lighthouse, GPU memory reclamation and field Core Web Vitals remain outstanding.

## Phase 3.8 owner acceptance corrections

Initial owner acceptance was 21/24 with three failures and no pending checks. The first-visit dialog relied on a short-lived root redirect marker consumed at render time. Direct visits bypassed it and refresh could lose the prompt. Any homepage without a supported preference now prompts until a choice or dismissal is recorded.

The original desktop Escape path and explicit URL routing worked in the test browser. The precise owner-specific failures remain unconfirmed. The previous dismissal handler forced English and relied on native focus behavior. The revised dialog explicitly wraps keyboard focus, closes on Escape or Dismiss, restores the visible trigger, unlocks scrolling and saves the displayed locale. The 365-day cookie never overrides a supported URL. Browser tests used a fresh preference cookie namespace on the local Django server.

Reviewed 132 entries per catalog. Revised 83 Persian, 89 Punjabi and 77 Simplified Chinese entries. All remain drafts. The approval registry is empty. The owner-approved Persian estimate term is recorded in the glossary.

Final verification passed 56 Django tests in 1.37 seconds and 3 motion tests. System checks, migration consistency, Ruff lint and format, frontend build, gettext compilation and Git whitespace checks passed. The focused catalog test initially excluded the plural entry from its count. The corrected test passed. GNU msgfmt reported 132 translated entries per locale and missing draft metadata for translator, team and revision date. npm reported an environment proxy warning. No production release or Phase 4 work occurred. The owner subsequently completed reacceptance.

## Phase 3 closure

On December 28, 2026, the owner accepted Phase 3 including milestone 3.8 for local development. The final acceptance score was 24/24 and the corrective retest passed 5/5 with no observations. The [acceptance record](ACCEPTANCE_CRITERIA.md#phase-38-owner-retest) lists the five checks. The technical baseline is 56 passing Django tests, three passing motion tests and three compiled gettext catalogs. Review covered 396 entries and revised 249.

The [contextual glossary](TRANSLATION_GLOSSARY.md) preserves the approved Persian estimate terminology. All three non-English catalogs remain drafts pending qualified linguistic review. The publication registry remains empty. Production remains health-only. Staff MFA, security and privacy review, deployment, hosting, provider activation, physical-device performance, Lighthouse, GPU memory reclamation, field Core Web Vitals and intermittent Cloudflare first-visit reliability remain open.

At that checkpoint, Phase 4 awaited separate authorization.

## Phase 4 local verification

December 29, 2026. Starting baseline d6526e5 on main was clean. Git denied creation of the feature branch lock, so the changes remain in the original working tree. Milestones 4.1–4.7 delivered shared navigation, services, areas, about and contact, pricing and reviews, FAQ and printable checklist, blog, legal drafts and error handling. Milestone 4.8 checked routes, security, responsive rendering and regressions. The owner subsequently accepted all 30 checks.

Native verification passed 79 Django tests in 1.84 seconds and three motion tests. Django checks, migration consistency, Ruff lint and formatting, frontend build, gettext compilation, catalog checks and Git whitespace checks passed. Each catalog has 214 entries, including 82 additions. All translations remain drafts. The npm proxy warning and missing draft translator, revision date and team metadata remain. No new dependency or migration was needed.

The local external-demo test client served localized pages, CSS, JavaScript and fonts with noindex. Unpublished articles, staff and admin routes returned 404. Docker socket access was denied. Container build and startup remain owner-local checks. No tunnel, deployment or provider was activated.

The browser checked 1440 × 900, 768 × 1024, 390 × 844 and 320 × 844. Evidence is in .phase4-evidence/. The simulated Persian print layout showed all 12 tasks. The owner accepted native English and Persian print previews. Production security, MFA, approval of legal content, deployment, provider activation, Lighthouse, physical-device performance, GPU memory, field Core Web Vitals and Cloudflare first-visit reliability remain open.

## Phase 4.9 verification

December 29, 2026. Original Phase 4 owner acceptance was 30/30 with no failures or pending checks. English and Persian native print previews passed. Phase 4.9 was separately authorized. Its owner review failed and prompted Phase 4.10.

Started on main at d6526e5 with all 44 accepted files present. Git denied creation of the branch lock. The current working tree retains the accepted implementation and the Phase 4.9 enhancements. No commit, push or merge occurred.

The nine gates covered benchmark research and search intent, seven service guides, seven city guides and supporting pages, homepage conversion, reviews, moving-day media, editorial planning, SEO and cleanup, then integrated localization and regression. See [research](CONTENT_SEO_STRATEGY.md) and [drafts](editorial/BRIEFS.md).

The final native run passed 101 Django tests in 2.09 seconds and three motion tests. Django checks, migration consistency, Ruff lint and formatting, frontend build, gettext and whitespace checks passed. Each catalog has 278 translated entries, including 64 additions. The catalogs remain drafts. npm warned about proxy configuration. Gettext reported unset translator, team and revision metadata. Generated CSS measured 52,129 bytes, up 1,265 bytes from the recorded Phase 4 size of 50,864. Navigation JavaScript remained 2,631 bytes.

The external-demo client returned 200 with noindex for localized pages and assets, and 404 for previews, draft articles, staff and admin. Docker socket access was denied. The native print layout and checklist were unchanged. The owner-local container smoke test remains open. Production security, deployment, provider activation, Lighthouse, physical-device performance, field Core Web Vitals and GPU memory verification remain separate gates.

## Phase 4.10 corrective verification

December 29, 2026. Phase 4.9 owner review passed 6/20 and failed 14/20 with zero pending. The original 30/30 result stands. The accepted checks covered estimate and internal links, cinematic playback and carousel, Persian terminology, language switching and RTL, mobile overflow, and quote and staff reference matching. The 14 failures concerned the depth and commercial presentation of the service and city pages, homepage, reviews, videos, blog and footer. The owner requested visible improvements on the normal development site. Phase 4 remains open.

The earlier pages relied on short summaries. Empty provider collections suppressed both trust sections, and the five articles existed only as documents. The footer grouped links horizontally. The replacement adds distinct home and office moving scenarios, local access questions, practical estimates and a vertical footer. The homepage shows three review layouts, three illustrated video positions and three reading cards. The five article pages are local drafts. All non-English copy remains subject to human review. See [measurements](CONTENT_SEO_STRATEGY.md#phase-410-rendered-copy) and [owner retest](ACCEPTANCE_CRITERIA.md#phase-410-owner-retest).

Browser evidence in .phase410-evidence/ includes 32 captures. Native Django development rendering was checked at 1440 × 900, 768 × 1024, 390 × 844 and 320 × 740. Samples included Persian RTL, Punjabi packing and Chinese blog pages. No horizontal overflow appeared in the sampled layouts. The browser advanced and reversed the journey, skipped to services and advanced the carousel. No errors or warnings appeared in the sampled cinematic console. The Persian footer contrast was corrected and checked again.

Final pytest reported 94 passes, 12 database setup errors and one warning in 1.99 seconds. PostgreSQL refused connections on 127.0.0.1:55432. The account, quote, staff, collision, external quote limit and four localized submission tests require a rerun. Three motion tests passed. Django checks, Ruff lint and formatting, frontend build, gettext compilation, catalog consistency, Compose configuration and Git whitespace checks passed. Migration detection reported no model changes. Database history remains unverified. Docker denied socket access, blocking build and startup. No new dependencies or migrations were introduced.

Each PO catalog contains 455 translated messages. Gettext warned about missing translator, team and revision metadata. npm warned about the proxy setting. Generated CSS is 54,781 bytes, up 2,652 from Phase 4.9. Navigation JavaScript remains 2,631 bytes. External-demo static collection succeeded. Local external-demo requests returned 200 with noindex for localized pages and CSS and 404 for the draft, trust fixture, staff and admin. No tunnel was activated.

Owner retesting, the database regression and container smoke test remain open. No eligible reviews or videos are connected. Production security, performance, deployment and provider approvals remain separate. Phase 5 requires authorization.

## Phase 4.11 editorial verification

December 29, 2026. Phase 4.10 owner acceptance passed 21/24, with zero failed and three pending. The original Phase 4 result remains 30/30. The owner requested removal of two educational sections, complete article translations and room inside the article border. The homepage retains the cinematic journey, carousel, company introduction, reasons to choose MoveMate, moving process, review and video placeholders, service areas, pricing, latest articles, FAQ, estimate CTA and footer.

The 15 localized Markdown bodies cover the five original drafts in Persian, Gurmukhi Punjabi and Simplified Chinese. All 20 local routes passed. Each catalog has 445 translated entries. Human review remains necessary. The previous article rule set both side paddings to zero. Browser measurements at 1440 × 900 showed 43.2px on each side and 36px vertically in the 784px reading card. At 768 × 1024 the sides measured 32px. At 320 × 740 they measured 18px with 22px vertically. The 390 × 844 Persian footer was right aligned and readable. No sampled page overflowed horizontally. The homepage displayed three article cards and the first opened the checklist. Six captures are in .phase411-evidence/.

The focused suite passed 39 tests. The final explicit testing-settings run reported 99 passes, 12 database setup errors and one warning in 1.90 seconds. PostgreSQL refused connections at 127.0.0.1:55432. Live role and migration history checks remain blocked. Docker denied socket access. Compose configuration, Django checks, Ruff, frontend build, gettext compilation, catalog consistency, three motion tests and whitespace checks passed. There were no model changes. npm warned about proxy configuration. Gettext warned about missing translator, team and revision metadata.

Use the explicit testing settings for the owner-local run. The earlier unqualified container command used the application account and caused 106 setup errors. Keep that role without CREATEDB. At this checkpoint, owner review, the database regression and the container check were still pending.

## Phase 4 closure

December 30, 2026. **Phase 4 is complete and owner-accepted for local development.** Git closure awaits the owner. Phase 5 is next and requires separate authorization.

The original 30/30 acceptance stands. The initial Phase 4.9 review failed with 6/20 passed and 14 failed. Phase 4.10 recorded 21/24 passed, zero failed and three pending. Phase 4.11 passed all seven corrective checks, resolving the three outstanding items for an effective 24/24. Final observations were empty. See the [acceptance record](ACCEPTANCE_CRITERIA.md#phase-4-final-owner-acceptance).

The accepted public site includes seven detailed service pages, seven distinct city pages, the commercial homepage with its cinematic journey and service carousel, and clearly labelled Google review and Moving Days with MoveMate video placeholders. The blog has five complete articles in four languages, including 15 translated bodies, and the editorial plan retains 15 topic briefs. The shared reader resolves allowlisted Markdown by locale and slug, escapes text and limits links to known local routes. Draft previews remain restricted to development. The responsive footer, balanced article padding, Persian RTL, quote submission and session-protected confirmation passed review.

### Owner-local verification

The Docker build completed 36/36 steps in 13.2 seconds. Both images built successfully. PostgreSQL and Django web were healthy. Django found no issues, migration consistency reported no changes and the migration application check passed. All 20 localized article routes returned HTTP 200. The earlier motion suite passed 3/3.

The owner ran `docker compose exec web pytest --ds=config.settings.testing -q --tb=short` with 111 passing tests and three warnings in 3.61 seconds. Explicit testing settings resolved the earlier setup errors by selecting the separate test role. The warnings concerned the missing `/app/staticfiles/` directory in external-demo middleware tests. They are non-blocking locally. Production must collect static files and verify WhiteNoise delivery.

| Role | CREATEDB | SUPERUSER | CREATEROLE |
| --- | --- | --- | --- |
| movemate | False | False | False |
| movemate_test | True | False | False |

The owner verified these privileges on the running database. No privilege changes are required.

### Production gates

Publication requires qualified human translation and editorial review, verified company contact and operating details, approved pricing and legal copy, and explicit release approval. Reviews require genuine provider data and verified Google Business Profile integration. Customer videos require consent, captions and transcripts. No provider activation or paid service is authorized.

Remaining work includes advanced quotes and notifications, staff MFA and operational security, Phase 8 CMS integration, production SEO, indexing and structured data, accessibility and performance verification, deployment and static delivery. Local acceptance covers the development website.

## Phase 5 verification

December 30, 2026. Started from clean main at 34b1426, matching origin/main. The sandbox denied creation of the feature branch lock. Changes remain unstaged. At that checkpoint, Phase 5 was partially complete pending Docker verification and owner acceptance. Phase 6 requires separate authorization.

The audit, multilingual form, private storage, image processing, submission service, notification intents, staff integration and security checks are implemented. PostgreSQL 17.12 applied both migrations. A field-by-field comparison preserved all eight historical quotes. The new tables were empty after migration. The existing movemate role has no CREATEDB, SUPERUSER or CREATEROLE. movemate_test has CREATEDB only among these privileges.

The focused quote and external tests passed 32/32. The first full run had 131 passes and one outdated installed-app assertion. After adding notifications to the expected set, the explicit testing-settings suite passed 132/132 in 2.95 seconds. Three motion tests passed. Django checks, migration consistency, migration application, Ruff, frontend build, locked installation, gettext and whitespace checks passed. npm reported an HTTP proxy warning and gettext reported missing human reviewer metadata. A private reconciliation dry run reported zero missing files, orphans and expired keys.

Browser checks covered English at 1440 × 900, Punjabi at 768 × 1024, Chinese at 390 × 844 and Persian at 320 × 740. The sampled forms had no horizontal overflow. Keyboard navigation, selection and removal, validation, language switching and a Persian fictional confirmation worked. The homepage displayed its canvas and seven service cards. Six captures are in .phase5-evidence/. Staff retrieval was tested through Django rather than the browser.

Compose configuration passed. Docker socket permission denied blocked image, container health and volume recreation verification. The local external-demo tests used the isolated test database. No public tunnel, paid service or live provider was used.

## Phase 5.10 staff ordering retest

December 31, 2026. The owner passed 29/29 Phase 5 checks with zero failures and zero pending checks. At the original review, one observation remained open. A new fictional quote appeared in the third dashboard row. The owner requested a focused ordering retest. Phase 6 requires separate authorization.

### Owner-local Phase 5 verification

Docker built both images in 46.3 seconds across 36/36 steps. PostgreSQL and web were healthy. Django reported zero issues, migration consistency showed no changes and all quote and notification migrations applied. The owner ran `docker compose exec web pytest --ds=config.settings.testing -q --tb=short` with 132 passes and three warnings in 4.14 seconds. The warnings concerned the absent /app/staticfiles/ directory in external-demo middleware tests. They remain non-blocking locally. Production still requires static collection and WhiteNoise delivery checks. The earlier native run passed 132 tests without warnings and the motion suite passed 3/3.

The owner verified that movemate lacks CREATEDB, SUPERUSER and CREATEROLE. movemate_test has CREATEDB only among these privileges. The movingmate_private_photos volume was mounted at /app/private-media with movemate ownership and mode 0700. The recreated web container became healthy in 13.9 seconds and the same private image remained downloadable. The reconciliation dry run found zero missing files, orphans and expired keys at that time. The observed NotificationIntent count was two. External expenditure was CAD $0.

### Correction and verification

The staff list relied on the model's descending created_at and primary key order across both statuses. It had no status priority. The template iterates the queryset directly. The status update preserves created_at. The new staff-only ORM order ranks New before Contacted, then sorts each group by original created_at descending and primary key descending. It runs before the 50-row limit and retains status filters and attachment counts. No migration or record update is required.

Django checks, targeted Ruff lint and format checks and Git whitespace checks passed. Compiling the dashboard query with the PostgreSQL backend confirmed CASE, descending created_at and id, then LIMIT 50. The focused database-independent tests passed 23 with 12 deselected. The four selected staff and confirmation tests stopped during setup with one warning because PostgreSQL refused connections at 127.0.0.1:55432. At that checkpoint, the new priority regression and full 133-test suite required a running database. The earlier owner-local results above predate this correction.

Production still requires MFA, approved retention and privacy procedures, distributed rate limits, deployment and static delivery verification. Notification dispatch and retries remain future work.

## Phase 5 closure

December 31, 2026. All nine implementation milestones and the Phase 5.10 correction are complete and owner-accepted for local development. The original 29/29 review and 3/3 corrective retest give **32/32 passed**, zero failures, zero pending and no remaining observations. No Phase 5 implementation blockers remain. Git closure awaits owner execution. Phase 6 requires separate authorization.

The dashboard inherited QuoteRequest ordering by descending creation time and primary key across both statuses. It lacked status priority. The precise third-row placement was never independently reproduced. The accepted database query ranks New before Contacted, then orders by original submission time descending and primary key descending for ties. It applies the 50-row limit afterward. No migration or historical record changes were necessary.

### Final owner-local evidence

PostgreSQL became healthy in 5.6 seconds on loopback 127.0.0.1:55432. The owner ran `uv run --locked --env-file .env pytest --ds=config.settings.testing -q --tb=short`. The corrected native PostgreSQL suite passed **133 tests in 3.32 seconds**, with zero failures, skips or reported warnings.

The incremental web build completed 28/28 steps in 7.6 seconds and finished in 7.7 seconds overall. The web container became healthy in 10.6 seconds. Dependency and frontend layers were reused. The PostgreSQL image was unchanged.

The earlier 132-test Docker run, three staticfiles warnings, 3/3 motion result and private attachment persistence check belong to the pre-correction baseline above. The owner ran the corrected suite natively. Motion and persistence checks were not repeated. The earlier migration preserved eight quotes field for field. Additional external expenditure was CAD $0.

### Production requirements

Phase 6 owns notification delivery, asynchronous workers, retries and recovery. Phase 7 owns staff MFA, expanded filtering, pagination and dashboard operations. The Phase 5 list showed at most 50 requests. Production requires distributed abuse protection, operational security checks, deployment verification, static collection and WhiteNoise delivery.

Scheduled retention, physical deletion, legal holds and backup deletion procedures remain unfinished. JPEG, PNG and WebP are supported. HEIC is unsupported. Re-encoding does not provide comprehensive malware scanning. Qualified reviewers must approve translations and editorial content. Business details, pricing, legal copy, reviews and customer media require verification and approval before publication.

## Sprint 1 verification

December 31, 2026. Started on clean main at `a28fdce2e44f52db5b8b73beff762e6c576bdf3b`, matching origin/main. Phase 5 is committed and accepted. Sprint 1 covers Phases 6 and 7. At this initial checkpoint, owner acceptance and live infrastructure verification were pending. No paid services or external delivery. Additional cost CAD $0.

- S1.1 reconciled the existing atomic quote workflow and staff model. S1.2 added Compose Redis, Mailpit, Celery worker and scheduler. Configuration validated locally.
- S1.3–S1.7 implemented durable state, localized acknowledgements, company messages, asynchronous polling, retries and recovery. PostgreSQL locking and in-memory message tests passed.
- S1.8–S1.10 implemented the paginated dashboard, MFA, recovery, shared rate limiting, protected downloads, CSV and audit. Tests used isolated cache and email backends.
- S1.11 passed native regression. The Docker socket denied access. Redis, Mailpit and SMTP were unavailable locally. Live worker, scheduler, shared Redis limits, SMTP delivery and container readiness require owner-local checks.
- S1.12 documents [startup](../README.md#start-locally), [testing](TESTING_STRATEGY.md#sprint-1-regression) and [owner acceptance](ACCEPTANCE_CRITERIA.md#sprint-1-owner-walkthrough). Sprint 2 awaits authorization.

Three migrations applied on native PostgreSQL. The comparison retained one user, ten quotes, one attachment and four historical intents field for field across existing columns. All four remained disabled with zero attempts. No new historical intents were created.

The initial native suite passed 154 tests in 12.43 seconds and three motion tests in 271.58 ms. Django checks, migration consistency, Ruff, uv lock, frontend build, gettext, Compose configuration and Git whitespace checks passed. Each draft catalog contains 470 translated messages. Gettext flagged missing revision date, translator and team headers. npm warned about the http-proxy environment setting. No human translation approval is implied.

## Sprint 1.13 owner acceptance and technical correction

December 31, 2026. The owner accepted Sprint 1 with [26/26 checks passed](ACCEPTANCE_CRITERIA.md#sprint-1-owner-walkthrough), zero failed, zero pending and zero outstanding functional observations. The owner verified local customer and company delivery in Mailpit, all four languages, separate delivery states and recovery after a Mailpit outage. MFA enrollment, TOTP, recovery, staff access controls, dashboard operations and mobile usability passed. Additional expenditure was CAD $0.

Owner-local dependency synchronization and MFA key setup succeeded. After a transient GHCR metadata timeout, the second Docker build completed 32/32 steps in 30.7 seconds. All six services were healthy. Redis returned PONG and one Celery node replied pong. Django checks, migration consistency, pending migration and tracked whitespace checks passed.

The original Docker run reported 153 passed, one failed and three known staticfiles warnings in 24.05 seconds. The production settings test inherited MOVEMATE_CAPTURE=1 and triggered the intended production rejection. The owner's diagnostic with capture disabled passed in 0.06 seconds. The test helper now sets explicit capture and staff defaults with pytest monkeypatch. The rejection test explicitly enables capture and checks the error. Production settings remain unchanged.

Both inherited capture modes passed 14 settings tests each in 0.03 seconds. The focused live Redis test passed in 2.66 seconds. The final capture-enabled native PostgreSQL run with live Redis passed **156 tests in 14.11 seconds**. Ruff passed for both affected files. The [testing procedure](TESTING_STRATEGY.md#sprint-1-regression) recorded the container rerun pending at that checkpoint. Docker socket access was denied during this session. At that checkpoint, the corrected container run and owner Git closure remained pending. Sprint 2 requires separate authorization.

Production still requires approved email content and sender, managed secrets, private Redis, trusted proxy configuration, distributed public abuse protection, retention and deployment verification. Staff routes remain disabled in production.

## Sprint 1.14 final verification

December 31, 2026. **Sprint 1 is technically verified and owner accepted, ready for Git closure.** The owner rebuilt the web image. All 28 steps finished in 5.1 seconds, with overall build completion in 5.2 seconds. The web container became healthy in 13.9 seconds. Local email capture remained enabled and the live Redis check used `MOVEMATE_TEST_REDIS_URL=redis://redis:6379/0`.

The corrected Docker PostgreSQL regression passed **156/156 in 27.32 seconds**, with zero failures and zero skips. Three previously documented warnings concerned the missing `/app/staticfiles/` directory in external-demo tests. Production static collection and WhiteNoise delivery still require deployment verification.

The final record includes 156/156 native PostgreSQL tests, 3/3 motion tests and 26/26 owner checks with no outstanding observations. Additional expenditure was CAD $0. All Sprint 1 technical gates passed. Original Phases 6 and 7 are technically and functionally complete for local development. Git closure remains pending. Sprint 2 requires separate authorization. Production restrictions and outstanding release requirements remain in effect.

## Sprint 2 recovery

December 31, 2026. Sprint 1 closed at `7589461fef80859db1f1932fc8b6ac38a06afcb5` with 26/26 owner checks, 156 native and Docker tests and three motion tests. Sprint 2 covers original Phases 8–10. Owner acceptance remains pending. Additional expenditure was CAD $0.

The first workspace interruption occurred during inspection. A later interruption occurred during browser verification after the Persian homepage and assistant link appeared. The previous checkpoint passed eleven focused content tests and six chatbot tests. A live Celery worker processed a mock job over Redis on an isolated queue. Django checks, gettext compilation and the frontend build passed at that checkpoint.

The migration comparison preserved twelve quotes, one private attachment, one staff account, its encrypted factor, eight recovery codes, eight notification intents and six delivery attempts. The recovery inspection confirmed all four migrations applied, including the video migration, with 45 entries, 180 revisions and 20 article drafts. No additional migration was needed. A further workspace transport interruption occurred during localization edits. These interruptions concerned execution access.

### Sprint 2.13 verification

The first integrated run returned 160 passes and 15 failures. Unnamed routes triggered a locale middleware exception, and local draft articles lost the noindex header. The app inventory and capture fixture also needed the new applications and CMS flag. All 15 affected checks passed after correction. The final native PostgreSQL run with live Redis returned **175 passed in 25.91 seconds**, zero failures and zero skips. Motion passed 3/3 in 175.49 ms. Django system and migration checks, Ruff, dependency lock, gettext, frontend build, Compose configuration and Git whitespace checks passed.

Recovery isolated custom entry keys, normalized imported and edited display orders, moved the assistant above the journey controls, added localized loading and photo guidance and verified publication and translation approval. Docker socket access was denied at `unix:///Users/saman/.docker/run/docker.sock`. The corrected Docker regression requires the owner-local command. Owner acceptance remains pending.

## Sprint 2.15 corrective verification

January 1, 2027. Sprint 2 remains open for owner reacceptance. The owner’s 30-step Docker build finished in 6.3 seconds. All six services were healthy. Django and migration checks passed. The owner’s Docker PostgreSQL run passed 176 tests in 48.66 seconds with no failures or skips and three known external-demo staticfiles warnings. The original acceptance was 27/30 with zero pending. Checks 21–23 failed on article generation, translation and failure recovery. The English article “professional moving” failed at 2:08 a.m. with broker_unavailable.

Sprint 2.14 reproduced a refused AMQP connection from the staff request. The active Redis worker registered content.generate on celery. Binding that task to config.celery.app restored Redis dispatch. The initial focused run reported four passes, two failures and a teardown error. Sprint 2.15 fixed the malformed-response retry policy, tested registered task behavior instead of proxy identity and isolated broker overrides with reversible test fixtures. The seven focused AI tests passed in 7.98 seconds. An authenticated request, a simulated transient failure, manual retry and two translations ran through Redis and a real Celery worker on an isolated queue. The article opened in the staff editor. Both translations remained drafts. Duplicate requests produced one article. Direct publication was rejected.

The messenger uses a localized navy and mint launcher, timestamped messages, a scrolling history, keyboard submission and localized public links. The browser exposed a missing Persian packing keyword. The retest confirmed Persian packing and pricing links, Enter, Escape, focus restoration, scrolling and quote form access. English service, city and photo links worked. Desktop, tablet and phone checks covered 1440 × 900, 768 × 1024, 390 × 844 and 320 × 740. No browser console errors appeared. Automated checks covered all four locales and the complete quote flow.

The final native PostgreSQL run with live Redis passed **183 tests in 30.38 seconds** with no failures or skips. Three motion tests passed. Django checks, migration consistency, Ruff, dependency lock, frontend build, gettext, Compose configuration and whitespace checks passed. No migration was required. Docker denied access to the local socket, so running image consistency and the corrected Docker regression remain owner-local checks. A stale image contribution remains unverified. Additional expenditure was CAD $0.

Mock translations can retain English phrases. Human approval, production provider controls, verified media consent and the existing launch gates remain required. Follow the [six corrective checks](ACCEPTANCE_CRITERIA.md#sprint-215-owner-reacceptance). Sprint 3 remains outside this work.

## Sprint 2.16 autonomous verification

January 1, 2027. The historical owner result remains 27/30. Checks 21–23 failed before the broker correction. The 176-test Docker and 183-test native results above describe earlier runs. The current native PostgreSQL suite with live Redis passed **183 tests in 28.84 seconds**, zero failures and zero skips. The three previous motion tests remain the baseline. The frontend rebuild, Ruff, Compose configuration and Git whitespace checks passed.

The repository and Docker CLI were accessible. The desktop-linux context resolved to the existing local socket. The command `docker version --format "{{.Server.Version}}"` returned `permission denied while trying to connect to the docker API at unix:///Users/saman/.docker/run/docker.sock`. This session has no supported shell escalation or socket approval. The underlying permission source remains unconfirmed. No image builds, container recreation, running image comparison or corrected Docker regression were possible. The scheduler publishes only notifications.dispatch and its schedule did not change. The local PostgreSQL connection, Redis-backed Celery worker and Mailpit readiness endpoint responded. SMTP port 1025 is internal to Compose.

The isolated browser run used real password and TOTP forms, PostgreSQL, Redis and an actual Celery worker on a unique queue. The mock article opened as a draft. Persian and Punjabi drafts referenced the selected English revision. Provider failure and retry produced one draft. Malformed output required a new request. Drafts offered review only. The integrated regression confirmed direct publication rejection with HTTP 409. The database checks found five jobs, four drafts, two fictional quotes and four submitted notifications. The test mailbox captured both customer and company messages for each quote. No development records were changed.

The browser exposed an automatic semicolon insertion error in Try again. An explicit focus target and a new asset version corrected it. The fresh run verified the loading indicator, error recovery, message timestamps, scrolling, multiline entry, Escape, focus restoration and Persian RTL. A four-locale sweep reached the rate limit and recovered after expiry. All 24 links opened the expected localized destinations. The 1440 × 900, 768 × 1024, 390 × 844 and 320 × 740 layouts showed no horizontal overflow or control overlap. Chrome reduced-motion emulation preserved launcher and dialog operation. The final browser console had no errors. Screenshots were inspected in session.

The initial fixture needed a loopback host allowlist. A later invocation selected the messenger-only case before the full case and reused its completion signal. Selecting one explicit test per run resolved that setup error. The last full browser fixture passed in 150.81 seconds. The separate messenger fixture passed in 134.47 seconds. The [browser workflow](TESTING_STRATEGY.md#sprint-216-isolated-browser-verification) and permanent policy in AGENTS.md assign routine technical verification to Codex. Only [subjective review](ACCEPTANCE_CRITERIA.md#sprint-216-subjective-review) remains for the owner. Docker verification is a separate access blocker. Production activation, human review, consent, security and deployment gates remain open. Additional expenditure was CAD $0.

### Sprint 2.16 Git handover

The earlier handover contained 88 unstaged files, including 42 modified and 46 untracked files. The updated inventory below supersedes its staging command.

## Sprint 2.17 startup verification

January 1, 2027. The owner reported an older chatbot after foreground Compose startup, a native PostgreSQL refusal after Ctrl+C and missing motion on another computer. The owner’s logs showed successful requests and task registration. The old Compose configuration copied application source into separate images without a source bind mount. Plain startup could reuse those images. The actual running image IDs are unavailable. The native connection failed after the database stopped. The latest chatbot is still uncommitted. The local main and origin/main references were both at 7589461, which already includes the cinematic implementation. The other computer’s revision and browser conditions remain unknown.

The [official local startup](../README.md#start-locally) generates credentials once, builds one application image and starts the stack. Initialization waits for an authenticated database check, migrates and imports missing entries before starting web, worker and scheduler. The setup script preserved existing files. Compose configuration passed with both the existing environment and a fresh 0600 file. The resolved service graph used the same application image for all four application services. The existing database and private media volumes retain their names. The build fingerprints CSS and all module imports, including Three.js and the dynamic scene.

Two temporary source snapshots used fresh locked Python and npm installations, independently compiled assets and catalogs, separate PostgreSQL test databases and temporary media. The committed baseline and the current working tree both rendered WebGL in a real browser. The baseline showed the cinematic journey and carousel without a chatbot. The working tree showed the new messenger, a working packing link, automatic playback, all six chapters, reverse scrolling, the carousel and the standard quote form in all four languages. The current build fingerprint was b96154ba55122096. All 18 relative module references resolved across 13 modules. No browser console errors appeared. These were native test servers, with no access to the owner's records.

The current snapshot imported 45 entries initially and zero on repeat. Startup tests confirmed that edits and drafts survived. The initial focused run exposed a test settings override issue. After correction 29 focused checks passed. The full native PostgreSQL run with live Redis passed 187 tests in 28.89 seconds. A subsequent nonpublic asset context adjustment passed 18 focused checks. Motion passed 3/3 on both snapshots. Django checks, migration consistency, Ruff, dependency lock and Compose configuration passed. Earlier live worker and browser evidence remains in the Sprint 2.16 record.

Docker access still failed on the socket at /Users/saman/.docker/run/docker.sock. Shell escalation is unavailable. Actual clean Docker startup, running image consistency, service health and the corrected container regression remain unverified. The [subjective review](ACCEPTANCE_CRITERIA.md#sprint-216-subjective-review) is pending. Production review, consent, activation and release gates remain in place. Additional expenditure was CAD $0.

## Sprint 2.18 conversation and closure

January 1, 2027. Sprint 2 is technically verified for local development and ready for Git closure. The original 27/30 owner result stands. Checks 21–23 failed before the broker correction. Subsequent automated staff-to-worker checks verified article generation, translations and failure recovery with human approval required. The owner approved all three subjective checks covering the launcher, messenger and Persian presentation.

Before the conversation correction, the owner ran `docker compose up --build -d --wait`. The shared application image built in 36/36 steps in 4.2 seconds. PostgreSQL, Redis, Mailpit, web, worker and scheduler were healthy and initialization exited. The owner’s Docker PostgreSQL regression with live Redis passed 187 tests in 52.36 seconds with zero failures or skips and three known external-demo staticfiles warnings. Running image IDs were not compared.

The reported “Hi” reached the unsupported-question fallback because the knowledge classifier had no greeting intent. The local assistant now handles common conversational phrases in all four languages. It uses only the previous topic within the current conversation for short answers, optional checklist offers and service follow-ups. Unsafe input is checked first. The existing public link and estimate confirmation policies apply. The visual design is unchanged.

The workspace disconnected during test editing. Recovery confirmed the conversation source and catalogs were saved and the tests needed adding. An initial focused run passed 18 checks and failed one because “piano” is an existing specialty service keyword. The unsupported-question test now uses a general insurance question. All three catalogs compiled and the corrected focused run passed 19 checks in 2.20 seconds.

Two isolated browser runs passed in 91.23 and 54.18 seconds. English and Persian greetings, moving questions, checklist links, packing follow-up, Persian RTL and keyboard submission worked. The loading indicator had changed the transcript height before the scroll check. Measuring before loading and scrolling after it ends restored automatic following while preserving the position of readers looking back. The rebuilt messenger showed no console errors and created no quotes.

The final native PostgreSQL suite with live Redis passed 192 tests in 30.33 seconds with zero failures or skips. The frontend build and Ruff checks passed. The prior motion result remains 3/3. The mock assistant has bounded phrase coverage, and new translations remain drafts. Production review, consent, security, provider activation and release gates remain open. Additional expenditure was CAD $0. Sprint 3 awaits authorization.

### Sprint 2.18 Git handover

Main at 7589461fef80859db1f1932fc8b6ac38a06afcb5 contains 45 modified and 50 untracked files, 95 total. The index is empty. The exact inventory doubles as the proposed staging command after authorization. It excludes generated assets, credentials, private media and evidence.

```bash
git add -- \
  .env.example \
  AGENTS.md \
  README.md \
  apps/chatbot/__init__.py \
  apps/chatbot/conversation.py \
  apps/chatbot/knowledge.py \
  apps/chatbot/management/__init__.py \
  apps/chatbot/management/commands/__init__.py \
  apps/chatbot/management/commands/chat_retention.py \
  apps/chatbot/migrations/0001_initial.py \
  apps/chatbot/migrations/__init__.py \
  apps/chatbot/models.py \
  apps/chatbot/views.py \
  apps/content/__init__.py \
  apps/content/ai.py \
  apps/content/forms.py \
  apps/content/importer.py \
  apps/content/management/__init__.py \
  apps/content/management/commands/__init__.py \
  apps/content/management/commands/bootstrap_local.py \
  apps/content/management/commands/import_content.py \
  apps/content/migrations/0001_initial.py \
  apps/content/migrations/0002_editorial_video.py \
  apps/content/migrations/__init__.py \
  apps/content/models.py \
  apps/content/publication.py \
  apps/content/tasks.py \
  apps/content/urls.py \
  apps/content/views.py \
  apps/content/workflow.py \
  apps/core/company.py \
  apps/core/content.py \
  apps/core/editorial.py \
  apps/core/localization.py \
  apps/core/public.py \
  apps/dashboard/views.py \
  apps/integrations/__init__.py \
  apps/integrations/editorial.py \
  apps/notifications/mail.py \
  apps/quotes/migrations/0005_quoterequest_origin.py \
  apps/quotes/models.py \
  apps/quotes/submission.py \
  compose.yaml \
  config/demo_urls.py \
  config/settings/base.py \
  config/settings/development.py \
  docs/ACCEPTANCE_CRITERIA.md \
  docs/ARCHITECTURE.md \
  docs/DATABASE_DESIGN.md \
  docs/DECISION_LOG.md \
  docs/DEPLOYMENT.md \
  docs/IMPLEMENTATION_PLAN.md \
  docs/INTEGRATION_STRATEGY.md \
  docs/PROJECT_STATUS.md \
  docs/SECURITY_PRIVACY.md \
  docs/TESTING_STRATEGY.md \
  frontend/build.mjs \
  frontend/motion/chat.js \
  frontend/public.css \
  locale/fa/LC_MESSAGES/django.po \
  locale/pa/LC_MESSAGES/django.po \
  locale/zh_Hans/LC_MESSAGES/django.po \
  scripts/setup_local.py \
  templates/base.html \
  templates/chatbot/body.html \
  templates/chatbot/history.html \
  templates/chatbot/page.html \
  templates/chatbot/widget.html \
  templates/content/blocks.html \
  templates/content/edit.html \
  templates/content/jobs.html \
  templates/content/library.html \
  templates/content/media.html \
  templates/content/pagination.html \
  templates/content/panel.html \
  templates/content/picture.html \
  templates/content/preview.html \
  templates/home.html \
  templates/public/article.html \
  templates/public/articles.html \
  templates/public/business.html \
  templates/public/footer.html \
  templates/public/landing.html \
  templates/public/overview.html \
  templates/public/page.html \
  templates/public/reviews.html \
  templates/public/videos.html \
  templates/staff.html \
  tests/browser_qa.mjs \
  tests/browser_qa.py \
  tests/test_chatbot.py \
  tests/test_content.py \
  tests/test_foundation.py \
  tests/test_notifications.py \
  tests/test_startup.py
```

Proposed commit message

`feat: implement multilingual CMS, AI editorial workflows and customer chatbot`

## Sprint 3 readiness

January 1, 2027. Sprint 3 started from clean main at 91d0cb957f1c68dfb84f34919eb21956deb52e6c, matching origin/main. Phases 11–13 are implemented for local review. Production stays health-only. No activation, deployment, Git writes or expenditure occurred. Sprint 4 requires separate authorization.

The review boundary supports disabled, local mock and explicitly authorized adapter modes. Only approved, attributed selections can appear. The CMS video workflow validates consent, hashes, captions and transcripts before publication and checks access on every request. The SEO policy uses approved origins and current source revisions. The site offers localized metadata, social cards and relevant service, city and article links. The first-party analytics option is off by default. Shared Redis limits, CSP, readiness checks, scheduled dry runs and audited holds protect the local workflows.

### Verification history

The initial focused suite passed 101 tests. Six new regression tests passed after workspace recovery, followed by four checks covering readiness, holds, article eligibility and chatbot conversion. The first integrated run passed 201 and failed one because a chatbot fixture lacked reviewer metadata. The corrected fixture checks both withheld and approved links. The focused retest passed. The final native PostgreSQL run with live Redis passed **202 tests in 29.07 seconds**, with no failures, skips or warnings. The three previously reported motion tests passed. The external-demo fixture now provides an isolated static directory for WhiteNoise indexing.

An isolated source snapshot installed 29 locked npm packages from the local cache and reproduced asset fingerprint c329b0b5a38f5762. Django checks, migration consistency, isolated migration application, catalog compilation, frontend build, dependency lock, Compose configuration and Ruff passed. Local static collection produced 112 files. Six representative responses matched collected bytes. No owner database was migrated or purged.

### Browser and performance

The isolated browser checked English, Persian, Punjabi and Simplified Chinese at 1440 × 900, 1280 × 720, 768 × 1024, 390 × 844 and 320 × 740. Checks covered WebGL, horizontal overflow, headings, labels, RTL, consent, service tracking, keyboard focus and Chinese validation. A separate reduced-motion JavaScript simulation showed the static poster, all six chapters and keyboard carousel navigation. It did not emulate the OS-level CSS preference. No browser console errors were observed. The first performance fixture truncated its response because it retained the original Content-Length. Correcting the fixture resolved this issue.

| Local lab sample | LCP | CLS | Observed interaction | TTFB | Median frame interval |
| --- | --- | --- | --- | --- | --- |
| English desktop, 1440 × 900 | 280 ms | 0.0017 | 32 ms | 117 ms | 17 ms |
| Persian warm cache, 390 × 844 | 180 ms | 0.0074 | 48 ms | 29 ms | 17 ms |

Desktop transfers were 766,358 bytes of JavaScript, 61,892 bytes of CSS and 73,628 bytes of fonts. The warm mobile sample reused scripts and CSS and transferred 44,680 font bytes. Local Django client medians across five warm requests were 8.3 ms for English home, 13.2 ms for Persian home, 7.6 ms for packing and 10.1 ms for quote. Each used two database queries. One packing chat response used ten queries and took 12.4 ms.

These are local samples. Field INP, Core Web Vitals, physical-device GPU behavior, production caching and load testing remain open. Complete screen-reader, zoom, contrast and device checks before release. The sample video fixtures verified access and file rejection, not playback of real customer media.

### Outstanding release gates

Docker denied socket access and the approval policy blocked escalation. Compose syntax passed. The updated container startup and regression remain unverified. npm audit reported zero vulnerabilities. The locked Python audit received HTTP 403 from OSV and remains open. The [testing procedure](TESTING_STRATEGY.md#sprint-3-local-verification) records the remaining commands. Complete the [owner decisions](ACCEPTANCE_CRITERIA.md#sprint-3-owner-decisions), verified provider setup, legal review, infrastructure hardening and production checks before release.

### Sprint 3 Git handover

The index is empty. The 72 paths below cover 55 modified and 17 untracked files. Use this exact command only after authorization. It excludes generated catalogs, dependencies, secrets, private media and temporary verification files.

```bash
git add -- \
  .dockerignore \
  .gitignore \
  README.md \
  apps/chatbot/management/commands/chat_retention.py \
  apps/chatbot/migrations/0002_conversation_legal_hold.py \
  apps/chatbot/models.py \
  apps/chatbot/views.py \
  apps/content/ai.py \
  apps/content/forms.py \
  apps/content/publication.py \
  apps/content/video.py \
  apps/content/workflow.py \
  apps/core/analytics.py \
  apps/core/company.py \
  apps/core/content.py \
  apps/core/localization.py \
  apps/core/migrations/0001_initial.py \
  apps/core/migrations/__init__.py \
  apps/core/models.py \
  apps/core/public.py \
  apps/core/publication.py \
  apps/core/security.py \
  apps/core/seo.py \
  apps/core/trust.py \
  apps/core/views.py \
  apps/quotes/limits.py \
  apps/quotes/management/commands/legal_hold.py \
  apps/quotes/management/commands/reconcile_photos.py \
  apps/quotes/management/commands/retention.py \
  apps/quotes/migrations/0006_quoteattachment_legal_hold_and_more.py \
  apps/quotes/models.py \
  apps/quotes/retention.py \
  apps/quotes/submission.py \
  apps/quotes/tasks.py \
  apps/quotes/views.py \
  compose.yaml \
  config/demo_urls.py \
  config/origins.py \
  config/settings/base.py \
  config/settings/development.py \
  config/settings/external_demo.py \
  config/settings/production.py \
  docs/ACCEPTANCE_CRITERIA.md \
  docs/ARCHITECTURE.md \
  docs/CONTENT_SEO_STRATEGY.md \
  docs/DATABASE_DESIGN.md \
  docs/DECISION_LOG.md \
  docs/DEPLOYMENT.md \
  docs/IMPLEMENTATION_PLAN.md \
  docs/INTEGRATION_STRATEGY.md \
  docs/PROJECT_STATUS.md \
  docs/SECURITY_PRIVACY.md \
  docs/TESTING_STRATEGY.md \
  frontend/build.mjs \
  frontend/motion/analytics.js \
  locale/fa/LC_MESSAGES/django.po \
  locale/pa/LC_MESSAGES/django.po \
  locale/zh_Hans/LC_MESSAGES/django.po \
  templates/base.html \
  templates/public/article.html \
  templates/public/error.html \
  templates/public/page.html \
  templates/public/reviews.html \
  templates/public/videos.html \
  templates/staff.html \
  tests/browser_qa.py \
  tests/conftest.py \
  tests/lab.js \
  tests/test_chatbot.py \
  tests/test_external_demo.py \
  tests/test_sprint3.py \
  tests/test_trust.py
```

Proposed commit message

`feat: prepare MoveMate for production with SEO, marketing and security hardening`
