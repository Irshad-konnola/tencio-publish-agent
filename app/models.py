from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Brief(Base):
    """The facts a person gives us for one post."""

    __tablename__ = "briefs"

    id: Mapped[int] = mapped_column(primary_key=True)
    facts: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    revisions: Mapped[list["Revision"]] = relationship(
        back_populates="brief", order_by="Revision.number"
    )


class Revision(Base):
    """One version of the caption for a brief."""

    __tablename__ = "revisions"
    __table_args__ = (UniqueConstraint("brief_id", "number", name="uq_revision_number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    brief_id: Mapped[int] = mapped_column(ForeignKey("briefs.id"))
    number: Mapped[int]
    caption: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    brief: Mapped[Brief] = relationship(back_populates="revisions")
    approval: Mapped["Approval | None"] = relationship()

    @property
    def approved_at(self) -> datetime | None:
        return self.approval.approved_at if self.approval else None


class Approval(Base):
    """A person's OK for one exact revision. Kept apart, because revisions never change."""

    __tablename__ = "approvals"

    revision_id: Mapped[int] = mapped_column(
        ForeignKey("revisions.id"), primary_key=True, autoincrement=False
    )
    approved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
