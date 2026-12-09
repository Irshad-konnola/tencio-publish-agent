# Tencio Publish Agent

Drafts an Instagram caption from facts you give it, waits for your approval, then publishes at a chosen time.

Status: just started. Only a health endpoint exists so far.

## Run it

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
