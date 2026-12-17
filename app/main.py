from fastapi import APIRouter, Depends, FastAPI, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Approval, Brief, Revision
from app.security import require_api_key
from app.schemas import BriefCreate, BriefOut, BriefStatus, RevisionCreate, RevisionOut

app = FastAPI(title="Tencio Publish Agent", version="0.0.1")
# Everything on this router needs the API key. Only /health is open.
router = APIRouter(dependencies=[Depends(require_api_key)])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/briefs", status_code=201, response_model=BriefOut)
def create_brief(data: BriefCreate, session: Session = Depends(get_session)) -> Brief:
    brief = Brief(facts=data.facts)
    session.add(brief)
    session.commit()
    session.refresh(brief)
    return brief


def lock_brief(session: Session, brief_id: int) -> Brief:
    """Lock the brief row, so new edits and approvals on it happen one at a time."""
    brief = session.get(Brief, brief_id, with_for_update=True)
    if brief is None:
        raise HTTPException(status_code=404, detail="Brief not found")
    return brief


@router.get("/briefs/{brief_id}", response_model=BriefStatus)
def get_brief(brief_id: int, session: Session = Depends(get_session)) -> BriefStatus:
    brief = session.get(Brief, brief_id)
    if brief is None:
        raise HTTPException(status_code=404, detail="Brief not found")
    latest = brief.revisions[-1] if brief.revisions else None
    return BriefStatus(
        id=brief.id,
        facts=brief.facts,
        created_at=brief.created_at,
        approved_revision=latest.number if latest and latest.approval else None,
    )


@router.post("/briefs/{brief_id}/revisions", status_code=201, response_model=RevisionOut)
def create_revision(
    brief_id: int, data: RevisionCreate, session: Session = Depends(get_session)
) -> Revision:
    lock_brief(session, brief_id)
    last = session.scalar(select(func.max(Revision.number)).where(Revision.brief_id == brief_id))
    revision = Revision(brief_id=brief_id, number=(last or 0) + 1, caption=data.caption)
    session.add(revision)
    session.commit()
    session.refresh(revision)
    return revision


@router.get("/briefs/{brief_id}/revisions", response_model=list[RevisionOut])
def list_revisions(brief_id: int, session: Session = Depends(get_session)) -> list[Revision]:
    brief = session.get(Brief, brief_id)
    if brief is None:
        raise HTTPException(status_code=404, detail="Brief not found")
    return brief.revisions


@router.post("/briefs/{brief_id}/revisions/{number}/approve", response_model=RevisionOut)
def approve_revision(
    brief_id: int, number: int, session: Session = Depends(get_session)
) -> Revision:
    brief = lock_brief(session, brief_id)
    revision = next((r for r in brief.revisions if r.number == number), None)
    if revision is None:
        raise HTTPException(status_code=404, detail="Revision not found")
    if revision is not brief.revisions[-1]:
        raise HTTPException(status_code=409, detail="A newer revision exists. Approve that one.")

    if revision.approval is None:  # approving twice is harmless
        revision.approval = Approval()
        session.commit()
        session.refresh(revision)
    return revision


app.include_router(router)
