# Tencio Publish Agent

Drafts an Instagram caption from facts you give it, waits for your approval, then publishes at a chosen time.

Status: just started. You can save a brief and add caption revisions. You can approve a revision. AI captions, scheduling and publishing are not built yet.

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

## Save a brief

Open http://127.0.0.1:8001/docs, choose `POST /briefs` and send:

```json
{ "facts": "Gym opens Monday. First week is free." }
```

`facts` must be 10 to 2000 characters, not counting spaces at either end.

## Revisions

- `POST /briefs/{id}/revisions` adds the next numbered caption (1 to 2200 characters).
- `GET /briefs/{id}/revisions` lists them in order.

A stored revision never changes: there is no endpoint to edit it, and a database trigger blocks `UPDATE` and `DELETE`. An edit is a new revision.

## Approval

- `POST /briefs/{id}/revisions/{number}/approve` approves one exact revision. Only the latest can be approved (otherwise `409`).
- `GET /briefs/{id}` shows `approved_revision`. A new edit makes it `null` again until you approve.

There is no login yet, so anyone who can reach the API can approve.

## Database

Settings are read from environment variables or `.env` (copy `.env.example`). Compose applies migrations when the API starts. Without Docker for the API:

```powershell
docker compose up -d db
alembic upgrade head
```

## Test it

The database tests use a separate `publish_test` database and are skipped if PostgreSQL is not running.

```powershell
docker compose up -d db
pytest
```
