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
