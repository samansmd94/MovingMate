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

For the corrected container regression, rebuild only web. The image copies the tests. Keep the existing capture-enabled configuration, database and Redis services.

```bash
docker compose build web
MOVEMATE_CAPTURE=1 docker compose up -d --wait --no-deps --no-build web
docker compose exec -e MOVEMATE_TEST_REDIS_URL=redis://redis:6379/0 web pytest --ds=config.settings.testing -q --tb=short
```

The owner completed this corrected run on December 31, 2026 with capture enabled. Docker PostgreSQL passed 156 tests in 27.32 seconds with zero failures, zero skips and three known warnings about the missing `/app/staticfiles/` directory in external-demo tests. See [Sprint 1.14 final verification](PROJECT_STATUS.md#sprint-114-final-verification) for the build and readiness timings.
