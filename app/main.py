from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Brief
from app.schemas import BriefCreate, BriefOut

app = FastAPI(title="Tencio Publish Agent", version="0.0.1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/briefs", status_code=201, response_model=BriefOut)
def create_brief(data: BriefCreate, session: Session = Depends(get_session)) -> Brief:
    brief = Brief(facts=data.facts)
    session.add(brief)
    session.commit()
    session.refresh(brief)
    return brief
