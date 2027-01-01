# Deployment plan

Target CAD 50–100 per month excluding development and advertising. At Phase 14 compare actual costs for hosting, domain, PostgreSQL, Redis, business and transactional email, AI, Google APIs, private media, backups and monitoring. Present any expected overrun before purchase.

Run Gunicorn behind Nginx or an approved equivalent with HTTPS, controlled forwarded headers and upload limits. Run PostgreSQL, Redis and Celery on private networks. Use separate production and staging secrets and data, nonroot containers where practical, health checks, static delivery, encrypted backups and monitoring for downtime, outbox lag and retention errors.

Deployment order is staging configuration, migration rehearsal against representative data, backup/restore check, launch review, authorized release, then smoke tests. Roll back application images where schema compatibility permits. Require an explicit recovery plan for irreversible migrations. Verify localized public pages, quote storage, staff MFA and approved email behavior before directing live traffic. Optional integrations stay in their approved disabled states until activated individually.

## Phase 1 local boundaries

Phase 1 Compose used a local development web process and PostgreSQL 17. Production settings do not trust forwarded headers. In Phase 14, configure a controlled proxy that strips inbound forwarding headers and derives scheme information from the verified TLS connection. Configure Django proxy trust only after validating the exact topology. Admin remains unmounted until MFA enforcement is tested in Phase 7.

Keep HSTS subdomain coverage and preload disabled until Phase 14 confirms ownership and HTTPS on every relevant subdomain. Django deployment checks report W005 and W021 in the meantime.

## Phase 1.1 isolated PostgreSQL verification

Historical verification only. Follow the [current Compose workflow](../README.md#start-locally) for development.

Owner-local logs show the original host-mounted hook was invoked directly and failed with `/bin/sh: bad interpreter: Permission denied`. PostgreSQL had already initialized the cluster. Restarts skipped the hook because the cluster existed, leaving the server accepting connections but the authenticated health probe failing because the application role was absent. The exact reason the mount was treated as executable at first boot is undetermined. A later inspection showed mode 0644. Diagnostics must target the explicit PostgreSQL role rather than infer credentials from the host or container OS login.

The database image packages the hook with LF line endings, root ownership and mode 0644. The official entrypoint sources it on first initialization. Bootstrap uses `postgres` as both role and database. The application role owns its dedicated database and has no cluster-wide creation privileges. The test role can create databases and has neither superuser nor role creation privileges. The application database revokes PUBLIC access. The authenticated application health check remains in place.

Run from the repository root in a local terminal with Docker running. Use a new Compose project for each clean attempt. Docker assigns free loopback ports for both services. The verification project gets its own named volume, containers and network. Keep the existing MoveMate project and its volume in place.

```bash
verify_project="movemate-phase11-$(date +%Y%m%d%H%M%S)-$$"
verify_compose() {
  POSTGRES_PORT=0 WEB_PORT=0 docker compose -p "$verify_project" "$@"
}
verify_compose config --quiet
verify_compose build db web
verify_compose up -d --wait db
verify_compose ps db
verify_compose logs --no-color db
verify_compose exec -T db sh -ec '
  export PGPASSWORD="$POSTGRES_PASSWORD"
  psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -U postgres -d postgres \
    -v app_user="$APP_DB_USER" -v app_db="$APP_DB_NAME" <<'"'"'SQL'"'"'
SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole
FROM pg_roles WHERE rolname IN ('"'"'postgres'"'"', :'"'"'app_user'"'"', '"'"'movemate_test'"'"') ORDER BY rolname;
SELECT datname, pg_get_userbyid(datdba) AS owner,
       has_database_privilege('"'"'movemate_test'"'"', datname, '"'"'CONNECT'"'"') AS test_can_connect
FROM pg_database WHERE datname = :'"'"'app_db'"'"';
SQL
  PGPASSWORD="$APP_DB_PASSWORD" psql -X -h 127.0.0.1 \
    -U "$APP_DB_USER" -d "$APP_DB_NAME" -Atqc "SELECT current_user, current_database(), 1"
  PGPASSWORD="$TEST_DB_PASSWORD" psql -X -h 127.0.0.1 \
    -U movemate_test -d postgres -Atqc "SELECT current_user, current_database(), 1"
'
verify_compose run --rm web python manage.py check
verify_compose run --rm web python manage.py migrate --noinput
verify_compose run --rm web python manage.py makemigrations --check --dry-run
verify_compose run --rm -e DJANGO_SETTINGS_MODULE=config.settings.testing web pytest
verify_compose run --rm web ruff check .
verify_compose run --rm web ruff format --check .
verify_compose up -d --wait web
curl --fail "http://$(verify_compose port web 8000)/health/"
verify_compose down
```

Check the first-start log for the sourced hook and successful initialization. Confirm db is healthy, both TCP queries succeed, the application role owns its database, the test role has CREATEDB, and the test role's application database CONNECT check is false. The full pytest run verifies that the test role can create and use an isolated test database. Shutdown retains the verification volume.

The original partially initialized volume still requires an owner decision. After fresh-volume verification, an authorized recovery can back up and inspect the original cluster, verify its actual administrator, and repair the missing database objects in place. Phase 1.2 authorized switching development to a fresh named volume while retaining the original. Any in-place repair or data transfer still requires separate approval. An image rebuild or a password change does not replay the initialization lifecycle.

## Phase 1.2 permanent development volume and tooling

The following commands describe the historical Phase 1.2 check.

The default `movingmate` Compose project now attaches `movingmate_postgres_data_v2` (logical name `postgres_data_v2`). The first startup applies the packaged PostgreSQL 17 bootstrap hook to that fresh development volume. The original `movingmate_postgres_data` and the Phase 1.1 verification volume `movemate-phase11-20261212150232-19692_postgres_data` remain separate. No data is transferred. Use the existing local `.env` if present and preserve all volumes when stopping Compose.

The web image leaves `/app` root-owned and runs as `movemate` (UID 10001). It creates an owner-only directory under `/tmp` and sets `RUFF_CACHE_DIR` and pytest's `cache_dir` for container use. Local tooling retains its ordinary cache settings.

Run in the repository root with Docker Desktop running. Stop at the first failing check.

```bash
docker compose config --quiet
docker compose build db web
docker compose up -d --wait db
docker compose logs --no-color db
docker compose ps db
docker compose run --rm web sh -ec 'id; ls -ld /app /tmp/movemate-tool-cache; test "$(id -u)" -eq 10001; test ! -w /app; test -w /tmp/movemate-tool-cache'
docker compose run --rm web python manage.py check
docker compose run --rm web python manage.py migrate --noinput
docker compose run --rm web python manage.py makemigrations --check --dry-run
docker compose run --rm -e DJANGO_SETTINGS_MODULE=config.settings.testing web pytest -v
docker compose run --rm web ruff check .
docker compose run --rm web ruff format --check .
docker compose up -d --wait web
docker compose ps
curl --fail "http://$(docker compose port web 8000)/health/"
docker compose down
```

On first initialization, expect the packaged hook to be sourced and the database to become healthy. Expect all 18 tests to pass, pytest and Ruff to report no cache permission diagnostics, and HTTP health to return `{"status":"ok"}`. The final command retains the new volume for regular development.

## Phase 5 private storage

Compose mounts private_photos at /app/private-media. The image prepares the directory for the non-root movemate account with mode 0700. Keep it outside static collection and all public routes. Verify ownership and persistence after recreating only the web service. The test profile uses an isolated temporary directory. Phase 14 must enforce the multipart cap at the proxy, validate shared private storage, monitor disk and decoder resource use, and verify static delivery. Never expose the development profile publicly.

## Sprint 1 local services

Follow [startup](../README.md#start-locally). Compose uses one non-root app image for init, web, worker and scheduler. Redis 7 uses loopback port 56379 for native access. Mailpit v1.27 exposes its UI only at 127.0.0.1:8025. SMTP stays on the Compose network. No relay is configured. Preserve the existing database and private media volumes. Use one scheduler.

Set `MOVEMATE_MFA_KEY` in the ignored local environment. `MOVEMATE_CAPTURE` defaults to 1 in local Compose and 0 in native development. Use 1 only for fictional submissions. `MOVEMATE_MAX_ATTEMPTS` accepts 1–10 and defaults to 5. `MOVEMATE_STAFF_RECIPIENT` defaults to sales@example.test. `MOVEMATE_STAFF_ORIGIN` controls the optional link. Compose supplies `MOVEMATE_MAIL_HOST=mailpit` and `MOVEMATE_REDIS_URL=redis://redis:6379/0`. Native Redis uses 127.0.0.1:56379.

Inspect `docker compose ps` and `docker compose logs --tail=30 worker scheduler` locally for failures. Check authenticated database readiness, broker ping, Mailpit readiness, worker ping and scheduler state freshness. A healthy process alone cannot prove delivery. Monitor age of eligible work, expired leases and failures. Never publish the development stack. Production rejects local capture and staff activation flags. Live services need separate configuration and approval.

## Sprint 2.17 local startup

The [official Compose workflow](../README.md#start-locally) uses a private one-time environment file and one application image per Compose project. The web build owns that image. The worker, scheduler and init service reuse it. The database retains its separate PostgreSQL 17 build and existing named volume. The application image compiles Tailwind, Three.js modules and gettext catalogs. Django serves development static assets directly. Production static collection and delivery remain separate release gates.

The init service waits for an authenticated database health check, then runs migrations and the missing-entry import in sequence. A failure blocks the application services. Existing editorial revisions, staff accounts and MFA factors remain intact. A completed init container is expected. On updates, rebuild the application image and let Compose reconcile the dependent services. Avoid partial image builds that leave long-running processes on different revisions.

Keep the original credentials for existing volumes. The bootstrap password is necessary on a fresh database only. The setup script creates credentials without replacing existing files. Local capture accepts fictional addresses only. Production remains fail closed. Never publish a development service or its database.

## Sprint 3 release preparation

Continue using the [official Compose startup](../README.md#start-locally). The local readiness endpoint checks database and cache connectivity. Health remains independent of both. The production URL configuration still mounts health only. Keep private media and credentials outside the build context. Validate the shared image, migrations, local capture and service health before any later release.

For an authorized deployment, supply approved hosts and an HTTPS canonical origin, separate production credentials and private PostgreSQL and Redis connections. Verify TLS termination and trusted proxy handling before adding forwarded headers. Configure non-root Gunicorn behind a bounded reverse proxy. Redact query strings, bodies and private identifiers from access logs. Collect static files into a fresh directory and verify fingerprints, MIME types and compression. Test backup restoration and deletion replay. Monitor worker and scheduler health, outbox lag, storage and retention errors. Keep live services and public routes disabled until release approval.
