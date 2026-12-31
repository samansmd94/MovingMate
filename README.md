# MoveMate

MoveMate is a Django website for moving services in Metro Vancouver, BC, Alberta and across Canadian provinces. The local demo includes a cinematic homepage, a quote workflow and an English staff dashboard. The owner accepted Phase 3 and milestone 3.8 for local development on December 28, 2026. The owner accepted Phase 4 for local development on December 30, 2026. Phase 4 Git closure is recorded at 34b1426. The owner accepted Phase 5 for local development on December 31, 2026. All 32 checks passed across the original and corrective reviews. Phase 5 is committed at `a28fdce`. The owner accepted Sprint 1 on December 31, 2026 with 26/26 checks passed. All six services were healthy. Mailpit delivery, outage recovery, MFA and staff operations passed. The capture-enabled native PostgreSQL suite passed 156 tests with live Redis. The corrected Docker PostgreSQL suite passed 156 tests with live Redis and three documented staticfiles warnings. All three motion tests passed. Phases 6 and 7 are technically and functionally complete for local development. Git closure remains pending. Additional expenditure was CAD $0. Sprint 2 requires separate authorization. See the [verification record](docs/PROJECT_STATUS.md#sprint-114-final-verification) and [owner walkthrough](docs/ACCEPTANCE_CRITERIA.md#sprint-1-owner-walkthrough). The Persian, Punjabi and Simplified Chinese catalogs remain drafts.

## Project documents

- [Requirements](docs/PROJECT_REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Design system](docs/DESIGN_SYSTEM.md)
- [Database design](docs/DATABASE_DESIGN.md)
- [API specification](docs/API_SPECIFICATION.md)
- [Security and privacy](docs/SECURITY_PRIVACY.md)
- [Integration strategy](docs/INTEGRATION_STRATEGY.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Testing strategy](docs/TESTING_STRATEGY.md)
- [Decision log](docs/DECISION_LOG.md)
- [Project status](docs/PROJECT_STATUS.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Acceptance criteria](docs/ACCEPTANCE_CRITERIA.md)

## Local foundation

For the complete operations stack, follow [Sprint 1 startup](#sprint-1-startup).

Prerequisites are Python 3.13, uv, Node 24 LTS with npm, and Docker with the Compose plugin. The Python and npm lockfiles are authoritative. Phase 1 includes a JSON liveness endpoint and the initial accounts migration.

### Compose startup

```bash
cp -n .env.example .env
docker compose config --quiet
docker compose build db web
docker compose up -d --wait db
docker compose run --rm web python manage.py migrate --noinput
docker compose up -d --wait web
curl --fail http://127.0.0.1:8000/health/
docker compose run --rm web pytest --ds=config.settings.testing -q --tb=short
docker compose down
```

The expected liveness response is `{"status":"ok"}`. The app endpoint checks HTTP process liveness. The database health check authenticates as the development app role and queries PostgreSQL. Compose starts web after that check passes. The database is bound to loopback port 55432 for native development, with port 5432 inside Compose. The named database volume survives shutdown.

### Native development and checks

```bash
cp -n .env.example .env
uv python install 3.13
uv lock --check
uv sync --locked
npm ci
npm run build
docker compose up -d --wait db redis
uv run --locked --env-file .env python manage.py check
uv run --locked --env-file .env python manage.py migrate --noinput
uv run --locked --env-file .env python manage.py makemigrations --check --dry-run
uv run --locked --env-file .env python manage.py runserver 127.0.0.1:8000
```

```bash
uv run --locked --env-file .env pytest --ds=config.settings.testing
uv run --locked ruff check .
uv run --locked ruff format --check .
```

Compose reads `.env` for interpolation. Native commands load it explicitly through uv. Keep the two development connections distinct: native connects to 127.0.0.1:55432 by default, web connects to db:5432. The database bootstrap creates a non-superuser application role and a separate local test role with permission to create ephemeral databases. Once PostgreSQL has initialized its persistent volume, changing environment variables alone does not change existing database roles.

### Production settings check

Run configuration validation with isolated values. This command checks settings and does not connect to a production database.

```bash
DJANGO_SECRET_KEY="$(uv run --locked python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')" \
DJANGO_DEBUG=0 DJANGO_ALLOWED_HOSTS=movemate.example \
POSTGRES_DB=config_only POSTGRES_USER=config_only \
POSTGRES_PASSWORD=config-validation-only POSTGRES_HOST=127.0.0.1 \
uv run --locked python manage.py check --deploy --fail-level ERROR --settings=config.settings.production
```

### Troubleshooting and verification status

If Docker reports an unavailable daemon, start Docker Desktop and confirm `docker info` before rerunning Compose. For database startup issues inspect `docker compose ps` and `docker compose logs db`. Changing credentials for an existing volume requires updating the roles with authorized database access. Preserve the volume. If npm cannot reach the registry and its cache is populated, use `npm ci --offline`. For package versions, verified commands and remaining owner-local checks, see [Project status](docs/PROJECT_STATUS.md).

Staff usernames use NFKC normalization and lowercase. Canonical storage accepts ASCII letters, digits and Django-style username punctuation. PostgreSQL rejects noncanonical writes and applies the username unique constraint to the canonical values. Admin and registration routes are absent. Staff email is stored for future recovery. No provider credentials are required by the foundation.


### Phase 1.1 PostgreSQL bootstrap

Compose builds a PostgreSQL 17 image that sources a packaged bootstrap hook on an empty data directory. The explicit bootstrap role and database are both `postgres`. Set `POSTGRES_BOOTSTRAP_PASSWORD` in the local environment to override the local default. Django uses the separate application credentials. The test role creates its own databases and cannot connect to the application database by default.

The regular Compose project now uses `postgres_data_v2` (`movingmate_postgres_data_v2` by default). Its first startup initializes a fresh development database. The original `movingmate_postgres_data` and the Phase 1.1 verification volume are retained. The change does not transfer data. See the [Phase 1.2 acceptance commands](docs/DEPLOYMENT.md#phase-12-permanent-development-volume-and-tooling).

The web image runs as `movemate`. Ruff and pytest use separate cache directories under the private, writable `/tmp/movemate-tool-cache` directory. These image-only defaults leave native tool settings and application source ownership unchanged.

## Cinematic homepage

With the existing local PostgreSQL service running, install locked dependencies and build the local CSS and motion modules. The development server serves them directly.

```bash
npm ci
npm run build
node --test tests/motion.test.mjs
uv run --locked --env-file .env python manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/. The hero plays automatically for 5.4 seconds. Pause or replay it, then scroll through the six chapters in either direction. The skip link goes directly to services. Reduced motion and unavailable WebGL use the illustrated layout. Local verification captures belong in the Git-ignored .motion-evidence directory. For the existing external-demo setup, run the frontend build before collecting static files with its isolated settings. The Docker web image also builds the motion assets.

## Phase 3 local startup and translation workflow

Use the existing local .env, PostgreSQL service, Python 3.13, Node 24, uv and GNU gettext. On macOS, install gettext with Homebrew if missing and add its bin directory to PATH. From the repository root run

```sh
export PATH="$(brew --prefix gettext)/bin:$PATH"
docker compose up -d db
uv sync --locked
npm ci
npm run build
uv run --locked python manage.py compilemessages -l fa -l pa -l zh_Hans --ignore=.venv --ignore=node_modules --ignore=staticfiles
uv run --locked --env-file .env python manage.py migrate --noinput
uv run --locked --env-file .env python manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/ or any localized homepage without a saved preference to see the language dialog. Direct links use /en/, /fa/, /pa/ and /zh-hans/. Append quote/ or quote/received/ for the corresponding workflow. Use fictional information only. Staff remains at /staff/ in local development.

Extract changed English messages using the command below. Review the diff, update the three UTF-8 PO files and check plural forms and named placeholders. Recompile using the startup command and restart Django. Generated MO files are ignored. Docker and CI install GNU gettext and compile from tracked catalogs.

```sh
uv run --locked python manage.py makemessages -l fa -l pa -l zh_Hans --ignore=.venv --ignore=node_modules --ignore=staticfiles --ignore=static --ignore=tests --ignore=frontend
uv run --locked --env-file .env pytest --ds=config.settings.testing -q --tb=short
node --test tests/motion.test.mjs
```

Each catalog contains 470 translated entries including one plural entry. All three await qualified linguistic review. See the [terminology glossary](docs/TRANSLATION_GLOSSARY.md) and [owner acceptance record](docs/ACCEPTANCE_CRITERIA.md#phase-38-owner-retest) for the 24/24 final result and 5/5 corrective retest.

## Phase 4 public website

Follow the local startup steps above. No new dependencies or migrations are required. Open /en/services/ or /fa/service-areas/ and switch languages to check the equivalent page. The same routes use en, fa, pa and zh-hans prefixes. The site has 27 public destinations including home and quote, plus session-bound confirmation. The [acceptance checklist](docs/ACCEPTANCE_CRITERIA.md#phase-4-owner-review) covers the public pages and print preview.

Run the frontend build and compile gettext after changing the interface. Use the existing PostgreSQL test role for the Django suite. The [architecture notes](docs/ARCHITECTURE.md#phase-4-public-content) describe contact configuration, publishing and future CMS boundaries.

## Phase 4.9 content and trust

The [strategy](docs/CONTENT_SEO_STRATEGY.md) and [editorial plan](docs/editorial/BRIEFS.md) are internal documents. The five drafts remain unpublished. The separate loopback-only trust fixture is available at /_preview/trust/ during local development.

## Phase 4 local acceptance

Use the startup commands above with development settings and DEBUG enabled. Open [the English homepage](http://127.0.0.1:8000/en/) and scroll past the carousel. Three clearly labelled Google review layouts, three illustrated video positions and three draft article cards appear on this page. The profile and player buttons are inactive. Visit [the blog](http://127.0.0.1:8000/en/blog/) for all five articles. Phase 4.11 provides full Persian, Punjabi and Simplified Chinese drafts at the same slugs. Switch language from any article to read the corresponding body. The English fallback notice appears only when a translation is missing.

For a container check, run `docker compose up -d --build --wait web db` and `docker compose exec web pytest --ds=config.settings.testing -q --tb=short`. Compose binds the web port to loopback and explicitly enables development previews through a private bridge. Use the native server or Compose on port 8000, one at a time. See the [owner results](docs/ACCEPTANCE_CRITERIA.md#phase-4-final-owner-acceptance) and [verification record](docs/PROJECT_STATUS.md#phase-4-closure).

The owner verified both healthy containers, 111 passing Django tests and all 20 localized article routes. Three external-demo middleware tests warned about the absent `/app/staticfiles/` directory. Production still requires static collection and WhiteNoise delivery checks. The local drafts and placeholders require publication approval before release.

## Phase 5 local quote verification

The following commands cover initial Phase 5 setup. Use the existing local environment and the updated lockfile. Start the regular development services, apply the two additive migrations and run the suite explicitly under testing settings.

```sh
docker compose up -d --build --wait web db
docker compose exec web python manage.py migrate --noinput
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check --dry-run
docker compose exec web python manage.py migrate --check
docker compose exec web pytest --ds=config.settings.testing -q --tb=short
docker compose exec web python manage.py reconcile_photos
```

Open /en/quote/ or the corresponding fa, pa or zh-hans form. Use fictional details and synthetic images. The local staff view offers protected downloads. To verify volume persistence, download a fictional attachment, run `docker compose up -d --force-recreate --no-deps --wait web` and download it again. Keep the existing volumes. Native development uses the same startup commands above with `uv sync --locked` and a private-media directory outside the static tree. See [Phase 5 closure](docs/PROJECT_STATUS.md#phase-5-closure).

### Phase 5.10 staff ordering

With the existing PostgreSQL container running, use `uv run --locked --env-file .env pytest --ds=config.settings.testing -q --tb=short tests/test_phase5.py::test_staff_quote_priority_and_contacted_chronology`. For the containerized site, run `docker compose build web` followed by `docker compose up -d --no-deps --wait web` because the image copies the source. The owner passed the [focused retest](docs/ACCEPTANCE_CRITERIA.md#phase-510-focused-owner-retest) and the final native PostgreSQL suite passed 133 tests. The earlier Docker run passed 132 tests with three staticfiles warnings.

## Sprint 1 startup

Use the [regression commands](docs/TESTING_STRATEGY.md#sprint-1-regression) for the corrected production settings tests and shared Redis check. The initial Docker regression inherited development capture in a production test. Test isolation now sets the intended flags for each test while preserving the production prohibition. No live providers were activated. Additional expenditure was CAD $0.

Use fictional data only. Keep the existing `.env`, database and private volume. The following setup generates a local MFA key only if absent or empty. Keep an encrypted backup separate from the database. Changing the key without a migration invalidates existing authenticator secrets.

```bash
umask 077
cp -n .env.example .env
uv sync --locked
uv run --locked python - <<'PY'
from pathlib import Path
from cryptography.fernet import Fernet
path = Path(".env")
entries = [line.partition("=")[2].strip() for line in path.read_text().splitlines()
           if line.startswith("MOVEMATE_MFA_KEY=")]
if len(entries) > 1:
    raise SystemExit("Resolve duplicate MFA key entries before continuing.")
if entries and entries[0]:
    Fernet(entries[0].encode())
else:
    key = Fernet.generate_key().decode()
    if entries:
        path.write_text(path.read_text().replace("MOVEMATE_MFA_KEY=", "MOVEMATE_MFA_KEY=" + key))
    else:
        with path.open("a") as file:
            file.write("\nMOVEMATE_MFA_KEY=" + key + "\n")
PY
export MOVEMATE_CAPTURE=1
docker compose up -d --wait db redis mailpit
docker compose build web worker scheduler
docker compose run --rm --no-deps web python manage.py migrate --noinput
docker compose up -d --wait --no-build web worker scheduler
docker compose ps
```

Use [staff login](http://127.0.0.1:8000/staff/login/), [quote form](http://127.0.0.1:8000/en/quote/) and [Mailpit](http://127.0.0.1:8025/). Existing staff keep their passwords. For a new local account run `docker compose exec web python manage.py create_demo_staff manager` and enter a unique password interactively. Enroll on a trusted device, scan the QR code locally and save the one-time recovery codes in a password manager. See [recovery and security](docs/SECURITY_PRIVACY.md#sprint-1-staff-security).

For daily use export the same capture setting and run `docker compose up -d --wait --no-build`. Stop with `docker compose stop scheduler worker web mailpit redis db`. Rebuild only changed application services after source or dependency edits. Leave capture off for normal development. A quote created with capture off stays disabled.

For native Django, stop the Compose web service and keep the database, Redis, Mailpit, worker and scheduler running. Use the same key and capture setting in both environments. Run `npm run build` for frontend changes, compile the three catalogs after translation edits and start `uv run --locked --env-file .env python manage.py runserver 127.0.0.1:8000`. Native Django uses loopback Redis and PostgreSQL. Only the container worker needs SMTP access.
