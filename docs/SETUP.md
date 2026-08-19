# Setup

**STATUS: PHASE 1 FOUNDATION**

## Local Root

`A:\Digital-Growth-OS`

## Implemented local foundations

The repository includes an uncustomized Next.js frontend and a testable FastAPI backend foundation. See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [ENVIRONMENT.md](ENVIRONMENT.md) for current verification and environment limitations.

## Environment Variables

When future implementation requires local configuration, copy `.env.example` to `.env` and supply values locally. Do not commit `.env`, credentials, access tokens, or connection strings.

## Docker Compose local development

Compose defines local PostgreSQL, the FastAPI API, and the Next.js frontend in [compose.yaml](../compose.yaml). Copy `.env.example` to ignored `.env`, then replace the clearly marked local password and signing-secret placeholders. These values are local development configuration only; do not reuse them outside the local environment or commit `.env`.

```powershell
Set-Location A:\Digital-Growth-OS
Copy-Item .env.example .env
docker compose up --build
```

After services are healthy, verify process health at `http://localhost:8000/api/v1/health`, dependency configuration readiness at `http://localhost:8000/api/v1/readiness`, and the dashboard at `http://localhost:3000`. The API container applies committed Alembic migrations before starting. Readiness currently confirms that a database URL is configured; it is not yet a live database query.

Stop the local stack with `docker compose down`. It intentionally retains the named PostgreSQL volume; remove a volume only when you explicitly intend to discard local data.

### Validation limitation

`docker compose --env-file .env.example config` passes in the current Codex sandbox. Container build/start/health validation is pending because this sandbox is denied access to the Docker user configuration and named pipe. No container, volume, image, or database was created here.

## Frontend

```powershell
Set-Location A:\Digital-Growth-OS\frontend
npm run dev
```

Validate with `npm run lint` and `npm run build`.

## Backend

```powershell
Set-Location A:\Digital-Growth-OS\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --factory --reload
```

Install dependencies only when the local virtual environment is absent:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Validate with `.\.venv\Scripts\python.exe -m ruff check . --no-cache` and `.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider`.

`/api/v1/health` is process health. `/api/v1/readiness` deliberately returns `503` until a database URL is configured; it is not a database connectivity check yet.

When the frontend is served separately at `http://localhost:3000`, set `CORS_ALLOWED_ORIGINS` to the JSON array shown in `.env.example`. CORS is disabled by default, credentials are not allowed, and only the currently exposed GET/POST methods and required headers are permitted.

## Database migrations

Set `DATABASE_URL` only in an ignored local environment file or shell session, using an async SQLAlchemy URL for a local PostgreSQL instance. Then run:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

The committed migration is validated offline with `alembic upgrade head --sql`. Do not apply it to a shared or production database without the required review and deployment approval.
