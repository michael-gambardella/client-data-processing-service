# Client Data Processing Service

A small backend service for secure ingestion and storage of client records (e.g. retirement accounts, plans). Built as an MVP that demonstrates **confidential data handling**, **auditability**, **REST APIs**, **tests**, and **CI**—aligned with financial-services and enterprise practices.

## Tech stack

- **Python 3.11+**
- **FastAPI** – REST API
- **PostgreSQL** – primary store
- **SQLAlchemy 2 (async)** – ORM, migrations via Alembic
- **pytest** – tests and coverage
- **GitHub Actions** – CI (lint + test)

## Features

- **REST API**: `POST /clients`, `GET /clients/{id}`, `GET /clients?status=active`, `PUT /clients/{id}/status`
- **Validation**: Input validation (email, `external_id` format), Pydantic schemas
- **Security**: API key auth with read vs write roles; no confidential data in logs
- **Audit**: Immutable `audit_log` table for create/update/status change
- **Soft deletes**: `deleted_at` instead of row deletion
- **Tests**: Pytest with coverage; CI runs against PostgreSQL

## Setup (step by step)

### 1. Clone and enter project

```bash
cd /path/to/client-data-processing-service
```

### 2. Create virtual environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. PostgreSQL

Ensure PostgreSQL is running and create a database:

```sql
CREATE DATABASE client_data_db;
```

### 5. Environment

Copy the example env and set your values:

```bash
cp .env.example .env
```

Edit `.env`: set `DATABASE_URL` and `DATABASE_SYNC_URL` (and optionally `API_KEY_READ`, `API_KEY_WRITE`, `SECRET_KEY`).

### 6. Run the service

Tables are created on startup (for local/demo). For production, use Alembic migrations.

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://localhost:8000  
- OpenAPI: http://localhost:8000/docs  

### 7. Run tests

Tests require PostgreSQL. Create a test DB and set `DATABASE_URL_TEST` (or use default below).

```bash
# Optional: create test DB
# CREATE DATABASE client_data_test;

export DATABASE_URL_TEST=postgresql+asyncpg://user:password@localhost:5432/client_data_test
pytest --cov=app --cov-report=term-missing
```

On Windows (PowerShell):

```powershell
$env:DATABASE_URL_TEST="postgresql+asyncpg://postgres:postgres@localhost:5432/client_data_test"
pytest --cov=app --cov-report=term-missing
```

## API summary

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/health` | None | Liveness check |
| POST | `/clients` | Write key | Create client |
| GET | `/clients/{id}` | Read/Write key | Get client by id |
| GET | `/clients` | Read/Write key | List clients; optional `?status=active` |
| PUT | `/clients/{id}/status` | Write key | Update status |

Send the API key in the header: `X-API-Key: <your-write-or-read-key>`.

## Metrics you can document

- **Test coverage**: `pytest --cov=app --cov-report=term-missing` (CI fails below 70%).
- **API latency**: Use FastAPI middleware or a tool like `locust` / `wrk`; document p95 before/after adding indexes (e.g. on `status`, `deleted_at`).
- **Validation**: Validation failures return 422; you can log and count them in middleware if needed.

## Project layout

```
app/
  main.py          # FastAPI app, lifespan
  config.py        # Settings from env
  database.py      # Async engine and session
  models/          # SQLAlchemy (Client, AuditLog)
  schemas/         # Pydantic request/response
  api/             # Route handlers
  services/        # Business logic + audit
  security/        # API key auth
tests/
  conftest.py      # DB and client fixtures
  test_api_clients.py
.github/workflows/ci.yml
```

## License

MIT or as required by your organization.
