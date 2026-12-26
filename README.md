# MoveMate

MoveMate is a multilingual moving company website for Metro Vancouver, BC, Alberta and interprovincial moves. Phase 0 documents the project before the Django foundation is built.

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
docker compose run --rm -e DJANGO_SETTINGS_MODULE=config.settings.testing web pytest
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
docker compose up -d --wait db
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
