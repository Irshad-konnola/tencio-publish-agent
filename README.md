# Tencio Publish Agent

Drafts an Instagram caption from facts you give it, waits for your approval, then publishes at a chosen time.

**Status:** work in progress. You can save a brief, add caption revisions and approve one. Captions come from a fake model by default, or a real model if you set a key. Scheduling and publishing are not built yet.

## Set up from a fresh clone

You need Git, Docker Desktop (running) and Python 3.12 or newer.

```powershell
git clone https://github.com/Irshad-konnola/tencio-publish-agent.git
cd tencio-publish-agent
copy .env.example .env
```

Open `.env` and replace `change-me` with a long random key. You can make one with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Start the API and PostgreSQL 17 (migrations run automatically):

```powershell
docker compose up -d --build
```

Check it: http://127.0.0.1:8001/health should show `{"status":"ok"}`.

Stop it with `docker compose down`. Add `-v` to also delete the database data.

## Use the API

Open http://127.0.0.1:8001/docs, click **Authorize** and paste your `API_KEY`. Every endpoint except `/health` needs it, sent as an `X-API-Key` header. Without it you get `401`. If the server has no key set, it answers `503`.

| Endpoint | What it does |
| --- | --- |
| `POST /briefs` | Save the facts for a post (10 to 2000 characters) |
| `GET /briefs/{id}` | Show the brief and `approved_revision` |
| `POST /briefs/{id}/revisions` | Add the next numbered caption (1 to 2200 characters) |
| `GET /briefs/{id}/revisions` | List the captions in order |
| `POST /briefs/{id}/draft` | Ask the model for a caption and save it as the next revision (not approved) |
| `POST /briefs/{id}/revisions/{number}/approve` | Approve one exact revision |

Rules:

- A stored revision never changes. There is no edit endpoint, and a database trigger blocks `UPDATE` and `DELETE`. An edit is a new revision.
- Only the latest revision can be approved (otherwise `409`). A new edit means the brief has no approved revision until you approve again.

Example from PowerShell:

```powershell
$headers = @{ "X-API-Key" = "<your key>"; "Content-Type" = "application/json" }
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/briefs -Headers $headers -Body '{"facts": "Gym opens Monday. First week is free."}'
```

## Run the tests

The database tests use a separate `publish_test` database. They are skipped if PostgreSQL is not running.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
docker compose up -d db
pytest
```

## Run the API without Docker

```powershell
docker compose up -d db
alembic upgrade head
uvicorn app.main:app --reload
```

The docs page is then at http://127.0.0.1:8000/docs.

## Captions: fake or real model

By default `POST /briefs/{id}/draft` uses a fake model that needs nothing. To use a real model, set these in `.env` and restart the API:

```
CAPTION_PROVIDER=anthropic
ANTHROPIC_API_KEY=<your key>
```

The model must reply through a tool with a JSON shape, and the app validates it before saving. If the model fails or returns something invalid, the API answers `502` and saves nothing. With `anthropic` selected but no key, it answers `503`. Each real draft costs a small amount on your Anthropic account.

## Settings

Read from environment variables, then `.env`. See `.env.example`.

| Name | Meaning |
| --- | --- |
| `DATABASE_URL` | PostgreSQL address used when you run the API on your machine |
| `API_KEY` | The key callers must send. No default |
| `CAPTION_PROVIDER` | `fake` (default) or `anthropic` |
| `CAPTION_MODEL` | Model name used when the provider is `anthropic` |
| `ANTHROPIC_API_KEY` | Needed only for `anthropic` |

The database password in `docker-compose.yml` is for local development only.
