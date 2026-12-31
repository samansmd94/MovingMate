FROM node:24-bookworm-slim AS assets
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci
COPY frontend/ frontend/
COPY templates/ templates/
RUN npm run build

FROM python:3.13-slim-bookworm
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /usr/local/bin/uv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH" UV_PYTHON_DOWNLOADS=never
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gettext \
    && rm -rf /var/lib/apt/lists/*
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked
COPY . .
RUN python manage.py compilemessages -l fa -l pa -l zh_Hans
COPY --from=assets /build/static/css/foundation.css ./static/css/foundation.css
COPY --from=assets /build/static/motion/ ./static/motion/
RUN useradd --system --uid 10001 --create-home movemate \
    && install -d -m 0700 -o movemate /tmp/movemate-tool-cache /app/private-media
ENV RUFF_CACHE_DIR=/tmp/movemate-tool-cache/ruff \
    PYTEST_ADDOPTS="-o cache_dir=/tmp/movemate-tool-cache/pytest"
USER movemate
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000", "--noreload"]
