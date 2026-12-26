# Project status

Phase 0 and its handover were accepted. Phase 1 was authorized in the current MoveMate workspace. Foundation files are present. Phase 1 stays open until the remaining local acceptance checks pass. Phase 2 needs separate explicit approval.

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
