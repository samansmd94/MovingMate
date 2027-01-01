# MoveMate

MoveMate is a four-language Django moving website with a cinematic Three.js journey, service carousel, quote requests, a customer messenger and an MFA-protected staff workspace. This setup is for local development with fictional data. The editorial provider is a local mock and email stays in Mailpit.

The local assistant handles greetings and short follow-ups in all four languages. Try “Hi” followed by “I’m moving next month”. The assistant can offer a checklist or link to a service. Estimates require explicit confirmation.

Sprint 3 adds publication checks, a local analytics option, shared request limits and retention reporting. The [readiness record](docs/PROJECT_STATUS.md#sprint-3-readiness) distinguishes local verification from release gates. Production still exposes only health checks.

## Start locally

Install Git, Python 3.9 or newer and Docker Desktop with Docker Compose v2. Start Docker Desktop. Python is used once to generate local credentials. Docker builds the frontend and Python environment.

```bash
git clone https://github.com/samansmd94/MovingMate.git
cd MovingMate
python3 scripts/setup_local.py
docker compose up --build -d --wait
```

Open [MoveMate](http://localhost:8000/) and [Mailpit](http://localhost:8025/). Use an `@example.test` address for fictional quotes. Compose waits for PostgreSQL, runs migrations and imports missing CMS entries before starting Django, the worker and scheduler. The initialization container exits successfully.

The setup script creates a private `.env` once and leaves an existing file intact. Keep the original credentials and MFA key with the existing volumes. The four-language catalogs and editorial drafts still require qualified review before publication.

### Daily use

| Task | Command |
| --- | --- |
| Restart the same version | `docker compose up -d --wait` |
| Rebuild after editing source, templates, dependencies or assets | `docker compose up --build -d --wait` |
| Stop and retain data | `docker compose stop` |

To update a clean checkout of main, run both commands in order.

```bash
git pull --ff-only
docker compose up --build -d --wait
```

A clone receives committed files only. Local edits become available to other people after an authorized commit and push. A plain restart uses the existing image. The rebuild uses Docker's layer cache.

### Optional staff account

Create an account once with an interactive password.

```bash
docker compose exec web python manage.py create_demo_staff manager
```

Sign in at [staff login](http://localhost:8000/staff/login/), enroll your authenticator and keep your recovery codes private. Existing accounts can sign in directly. Open [content](http://localhost:8000/staff/content/) or [mock editorial jobs](http://localhost:8000/staff/ai/).

### Troubleshooting

- **Old interface** — Rebuild with the command above. Check the browser address and refresh. The page uses one generated version for CSS and the complete JavaScript module graph.
- **Missing motion** — The illustrated journey appears when reduced motion is requested, WebGL is unavailable or rendering fails. In a supported browser with WebGL enabled, the hero starts automatically.
- **Connection failure** — Check Docker Desktop and `docker compose ps -a`. Use `docker compose logs init web` for startup errors. Ctrl+C stops foreground Compose services, including PostgreSQL. Native Django needs its supporting services running.
- **Existing database** — Keep the original `.env` and volumes. A new password does not update a database role in an initialized volume. The first setup generates the bootstrap password for a fresh volume.

See [advanced development and QA](docs/TESTING_STRATEGY.md#advanced-development), [deployment boundaries](docs/DEPLOYMENT.md) and [current verification](docs/PROJECT_STATUS.md#sprint-3-readiness).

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
