# Testing strategy

Run Ruff lint and format checks, Django system and migration checks, pytest, frontend build and applicable dependency audits in CI. Use PostgreSQL integration tests for constraints, locking and concurrent writes. Use deterministic providers, independently scoped test data, an in-memory email backend and a private temporary upload directory.

| Layer | Coverage |
|---|---|
| Unit | Input normalization, estimate constraints, locale and publication transitions, retention dates, provider response validation and quote status transitions |
| DB/integration | Atomic quote/outbox writes, idempotency race, storage rollback and orphan cleanup, notification retry, staff permissions and retention recovery |
| API | Field validation, CSRF, session isolation, duplicate retries, payload limits, rate limits and safe errors |
| Browser | Four locales, Persian RTL, mobile navigation, quote/manual address/photo flows, confirmation, MFA, content publication, exports and chat |
| Failure drills | Missing credentials, unavailable Redis/email/AI/Google services, stale translations, invalid uploads, expired sessions and private access denial |

Manually test keyboard and screen-reader navigation, focus restoration, errors, mobile overlays, print layout, and JavaScript-disabled quote submission. Measure LCP, INP and CLS under documented representative production conditions. Report actual results against the 2.5 s, 200 ms and 0.1 targets. Phase 0 uses documentation checks only.

## Phase 1

Use pytest with config.settings.testing. Tests connect through the dedicated local movemate_test role, create a randomly named PostgreSQL test database, use in-memory email and storage, and never read production database configuration from POSTGRES_* variables. Database-free tests explicitly select the Django client and settings paths without opening PostgreSQL. Verify the migration graph with makemigrations and verify actual migration execution separately on PostgreSQL 17.

### Phase 1.1 PostgreSQL bootstrap checks

Verify the initialization lifecycle through the isolated Compose project in the deployment document. Check first-start logs, authenticated application health, role flags and database ownership, test-role authentication and denied CONNECT on the application database. Run migrations, migration consistency, and the full PostgreSQL-backed pytest suite in that project. A TCP readiness result alone confirms the server is listening.

### Phase 1.2 container tooling checks

Verify the normal container pytest and Ruff commands without extra cache arguments. The image sets Ruff's cache path through RUFF_CACHE_DIR and pytest's through PYTEST_ADDOPTS. The application directory should be non-writable for the runtime user and the private temporary cache directory should be writable. A native check using equivalent temporary paths demonstrates tool configuration only. Container execution against the new PostgreSQL volume is required for final acceptance.

## Phase 5 regression

Use `docker compose exec web pytest --ds=config.settings.testing -q --tb=short` or the explicit native equivalent. The separate test role creates a temporary PostgreSQL database. The suite checks localized forms, file boundaries, sanitization, rollback, concurrent retries, staff access, expiry and reconciliation. Use synthetic fixtures only. The owner-local container check must include a web recreation and a repeated download.

## Sprint 1 regression

Run native checks with PostgreSQL running and the existing local environment. The dedicated test role creates a temporary database. The suite uses in-memory mail and cache, isolated storage and generated MFA keys.

```bash
uv sync --locked
uv run --locked --env-file .env python manage.py check
uv run --locked --env-file .env python manage.py makemigrations --check --dry-run
uv run --locked --env-file .env python manage.py migrate --check
uv run --locked --env-file .env python manage.py compilemessages -l fa -l pa -l zh_Hans --ignore=.venv --ignore=node_modules --ignore=staticfiles
uv run --locked --env-file .env pytest --ds=config.settings.testing -q --tb=short
uv run --locked ruff check .
uv run --locked ruff format --check .
npm run build
node --test tests/motion.test.mjs
docker compose config --quiet
git diff --check
```

Target `tests/test_notifications.py` and `tests/test_staff_operations.py` for focused checks. Verify concurrency on PostgreSQL, independent failure, retry exhaustion, lease expiry, session expiry, replay, CSV safety, CSRF and access denial. The [owner walkthrough](ACCEPTANCE_CRITERIA.md#sprint-1-owner-walkthrough) passed on December 31, 2026.

The live Redis check is opt-in. It uses two independent clients and separate Django Redis cache instances, with a unique prefix and synthetic identities. It verifies eight allowed attempts and a ninth rejection, account and peer isolation, independent MFA counters, hashed keys, integer values and a 300-second TTL. The test shortens two synthetic TTLs to one second to verify expiry. Other test keys expire naturally. Simulated connection failure returns 503 at both stages.

For the complete native regression use the local PostgreSQL and Redis services.

```bash
MOVEMATE_CAPTURE=1 MOVEMATE_TEST_REDIS_URL=redis://127.0.0.1:56379/0 uv run --locked --env-file .env pytest --ds=config.settings.testing -q --tb=short
```

Historical Sprint 1.13 commands precede the shared application image. Use the current Compose workflow for new runs.

```bash
docker compose build web
MOVEMATE_CAPTURE=1 docker compose up -d --wait --no-deps --no-build web
docker compose exec -e MOVEMATE_TEST_REDIS_URL=redis://redis:6379/0 web pytest --ds=config.settings.testing -q --tb=short
```

The owner completed this corrected run on December 31, 2026 with capture enabled. Docker PostgreSQL passed 156 tests in 27.32 seconds with zero failures, zero skips and three known warnings about the missing `/app/staticfiles/` directory in external-demo tests. See [Sprint 1.14 final verification](PROJECT_STATUS.md#sprint-114-final-verification) for the build and readiness timings.

## Sprint 2 regression

Use PostgreSQL and the separate test role. Set the test Redis URL to include both live integration tests. The worker uses a unique test queue. No live AI provider or external delivery is involved.

```bash
MOVEMATE_TEST_REDIS_URL=redis://127.0.0.1:56379/0 uv run --locked --env-file .env pytest --ds=config.settings.testing -q --tb=short
docker compose exec -e MOVEMATE_TEST_REDIS_URL=redis://redis:6379/0 web pytest --ds=config.settings.testing -q --tb=short
```

The Sprint 2.13 native suite passed 175 tests. See [Sprint 2 verification](PROJECT_STATUS.md#sprint-2-recovery) and the [30 owner checks](ACCEPTANCE_CRITERIA.md#sprint-2-owner-acceptance).

### Sprint 2.15 correction checks

Run the native command above with Redis enabled. The live editorial test runs an actual Celery worker on an isolated queue using PostgreSQL and authenticated staff requests. The separate dispatch failure test injects a transport error and checks the persisted state and retry limit. The final run passed 183 tests in 30.38 seconds. The focused chatbot and gettext run passed 14 checks in 1.93 seconds. Use the [current Compose setup](../README.md#start-locally) to check running image IDs and repeat the suite locally.

## Sprint 2.16 isolated browser verification

Codex runs the browser checks with local PostgreSQL and Redis, the existing locked environment and compiled frontend. Use the in-app browser with Playwright and viewport support. The opt-in fixture creates a unique PostgreSQL test database, temporary media, separate cookies and a Redis queue. It pre-fills the disposable staff login and TOTP controls only inside the test server. The browser submits the actual forms. No staff credentials are required from the owner. Email uses the in-memory test mailbox.

```bash
qa_dir=$(mktemp -d)
export MOVEMATE_BROWSER_DONE="$qa_dir/done"
.venv/bin/python -m pytest --ds=config.settings.testing -s -q --tb=short tests/browser_qa.py::test_browser_qa
```

Use the loopback origin printed by the fixture. In the Codex browser runtime, load the function definitions from `tests/browser_qa.mjs` without the ES module export keyword. Pass a fresh temporary tab, the browser viewport capability and that origin to `runBrowserQA`. Use only the test server. When the browser finishes, signal the fixture from the same shell environment or use the exact fresh path recorded at startup.

```bash
touch "$MOVEMATE_BROWSER_DONE"
```

The fixture verifies MFA audit history, draft states, retry count, persisted quotes and four captured notifications. For a focused messenger run, select `tests/browser_qa.py::test_messenger` and pass `true` as the fourth driver argument. Use one case and one new completion path per run. The full driver accounts for the 30-request window and waits for the confirmation link before reading a reference. Validate reduced motion using the browser’s rendering controls on a temporary tab, then restore the original setting.

The [Sprint 2.16 record](PROJECT_STATUS.md#sprint-216-autonomous-verification) records the actual browser results. Keep the [subjective review](ACCEPTANCE_CRITERIA.md#sprint-216-subjective-review) separate. The corrected Docker regression and running image comparison need a Docker-capable execution context.

## Advanced development

Docker Compose is the official startup method. Native tools are for development and testing. Use Python 3.13, uv, Node 24, npm and GNU gettext. The checkout must have its own local credentials. Keep PostgreSQL and Redis running. Avoid simultaneous web servers on port 8000.

```bash
uv sync --locked
npm ci
npm run build
uv run --locked python manage.py compilemessages -l fa -l pa -l zh_Hans --ignore=.venv --ignore=node_modules --ignore=staticfiles
uv run --locked --env-file .env python manage.py check
uv run --locked --env-file .env python manage.py makemigrations --check --dry-run
uv run --locked --env-file .env python manage.py migrate --check
node --test tests/motion.test.mjs
```

With the local Compose services running, use a different port for native debugging. The development defaults target PostgreSQL on loopback port 55432 and Redis on 56379. Run `uv run --locked --env-file .env python manage.py runserver 127.0.0.1:8127`. Restart after rebuilding assets so Django reads the new fingerprint. Native Django has no local SMTP endpoint. The Compose worker uses the internal Mailpit service. Keep test and production settings separate.

For a clean source check, archive the committed baseline and copy only intended tracked and untracked source files into a second temporary directory. Exclude local credentials, private media, generated catalogs, compiled assets, dependencies and screenshots. Build independently from lockfiles. Verify generated assets and use separate test databases and queues. When Docker is available, use unique project names, ports and volumes. Check that init, web, worker and scheduler resolve to the same application image and that the init service completed successfully before verifying public routes. A local Docker regression uses the dedicated test role.

```bash
docker compose exec -e MOVEMATE_TEST_REDIS_URL=redis://redis:6379/0 web pytest --ds=config.settings.testing -q --tb=short
```

Test updated assets on a fresh page. The launcher and journey entry points, dynamic module imports, Three.js dependencies and CSS should share one fingerprint. The illustrated fallback is expected under reduced motion, unavailable WebGL or rendering failure. Keep real provider activation and production deployment outside this workflow.

## Sprint 2.18 conversational regression

Compile the three catalogs and run focused checks before the native PostgreSQL suite with live Redis.

```bash
.venv/bin/python manage.py compilemessages -l fa -l pa -l zh_Hans --ignore=.venv --ignore=node_modules --ignore=staticfiles
.venv/bin/python -m pytest --ds=config.settings.testing -q --tb=short tests/test_chatbot.py tests/test_multilingual.py::test_catalogs
MOVEMATE_TEST_REDIS_URL=redis://127.0.0.1:56379/0 .venv/bin/python -m pytest --ds=config.settings.testing -q --tb=short
```

Use the isolated messenger fixture above for browser checks. Verify English and Persian greetings, the local or other-city question, the optional checklist and a packing follow-up. Check that the latest reply is visible at the bottom and that scrolling back preserves the reading position. The [closure record](PROJECT_STATUS.md#sprint-218-conversation-and-closure) distinguishes the owner’s earlier Docker baseline from the corrected native result.

## Sprint 3 local verification

Use the existing PostgreSQL test role and Redis with a disposable database. Run the focused tests and then one integrated suite after corrections.

```bash
MOVEMATE_TEST_REDIS_URL=redis://127.0.0.1:56379/0 .venv/bin/python -m pytest --ds=config.settings.testing -q --tb=short tests/test_sprint3.py
MOVEMATE_TEST_REDIS_URL=redis://127.0.0.1:56379/0 .venv/bin/python -m pytest --ds=config.settings.testing -q --tb=short
```

The focused Redis test requires the same URL as the integrated run. Use tests/browser_qa.py with the isolated fixture procedure above. Select test_sprint3_browser for opt-in and campaign checks. Select test_lab for timing. Read the data-lab attribute on the HTML element after five seconds. The test-only script samples LCP, layout shifts, interaction durations, transferred bytes and frame intervals. The script is absent from normal application pages.

The analytics endpoint accepts only estimate_click, quote_start, phone_click, contact_click, chat_open, chat_estimate_start, service_view and video_play. The server records quote_success and chat_quote_success after a new quote commits. Test consent withdrawal, form retries, confirmation refresh and duplicate chat confirmations. The browser cannot submit conversion events. No payload includes customer details.

For release verification, repeat dependency auditing with a reachable advisory service and the locked versions. Check the updated image only on an authorized Docker host. No new infrastructure is needed.

```bash
docker compose up --build -d --wait
docker compose exec -e MOVEMATE_TEST_REDIS_URL=redis://redis:6379/0 web pytest --ds=config.settings.testing -q --tb=short
```

See the [Sprint 3 record](PROJECT_STATUS.md#sprint-3-readiness) for lab results and outstanding manual accessibility checks.
