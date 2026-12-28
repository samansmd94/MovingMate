# Project status

Phase 0 and its handover were accepted. See the [production roadmap review](#production-roadmap-review) for the current checkpoint. The earlier sections record historical verification results.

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

Phase 4 public pages are next, pending separate owner authorization.
