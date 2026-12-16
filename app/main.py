from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Brief, Revision
from app.schemas import BriefCreate, BriefOut, RevisionCreate, RevisionOut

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


@app.post("/briefs/{brief_id}/revisions", status_code=201, response_model=RevisionOut)
def create_revision(
    brief_id: int, data: RevisionCreate, session: Session = Depends(get_session)
) -> Revision:
    # Lock the brief row, so two requests cannot both pick the same next number.
    if session.get(Brief, brief_id, with_for_update=True) is None:
        raise HTTPException(status_code=404, detail="Brief not found")

    last = session.scalar(select(func.max(Revision.number)).where(Revision.brief_id == brief_id))
    revision = Revision(brief_id=brief_id, number=(last or 0) + 1, caption=data.caption)
    session.add(revision)
    session.commit()
    session.refresh(revision)
    return revision


@app.get("/briefs/{brief_id}/revisions", response_model=list[RevisionOut])
def list_revisions(brief_id: int, session: Session = Depends(get_session)) -> list[Revision]:
    brief = session.get(Brief, brief_id)
    if brief is None:
        raise HTTPException(status_code=404, detail="Brief not found")
    return brief.revisions
