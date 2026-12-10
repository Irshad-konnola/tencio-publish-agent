# Tencio Publish Agent

Drafts an Instagram caption from facts you give it, waits for your approval, then publishes at a chosen time.

Status: just started. A health endpoint and a PostgreSQL container exist so far.

## Run with Docker Compose

Starts the API and PostgreSQL 17. Needs Docker Desktop running.

```powershell
docker compose up -d --build
```

- API: http://127.0.0.1:8001/health and http://127.0.0.1:8001/docs
- PostgreSQL: `127.0.0.1:5433`, user, password and database `publish` (local development only)

Stop it with `docker compose down`. Add `-v` to also delete the database data.

## Run without Docker

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for the API docs page.

## Test it

```powershell
pytest
```
