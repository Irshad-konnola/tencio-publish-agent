"""The shape of what the API accepts and returns."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Facts = Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=2000)]


class BriefCreate(BaseModel):
    facts: Facts


class BriefOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    facts: str
    created_at: datetime


# 2200 characters is Instagram's caption limit.
Caption = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2200)]


class RevisionCreate(BaseModel):
    caption: Caption


class RevisionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    brief_id: int
    number: int
    caption: str
    created_at: datetime
    approved_at: datetime | None


class BriefStatus(BriefOut):
    # The number of the latest revision if it is approved, otherwise null.
    approved_revision: int | None
