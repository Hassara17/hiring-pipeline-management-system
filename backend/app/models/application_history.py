
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ApplicationHistory(Base):
    __tablename__ = "application_history"

    __table_args__ = (
        CheckConstraint(
            "event_type IN ("
            "'APPLICATION_CREATED', "
            "'STAGE_CHANGED', "
            "'APPLICATION_REJECTED', "
            "'APPLICATION_REINSTATED', "
            "'INTERVIEWER_ASSIGNED', "
            "'INTERVIEWER_REMOVED', "
            "'FEEDBACK_SUBMITTED'"
            ")",
            name="ck_history_valid_event_type",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    application_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("applications.id"),
        nullable=False,
        index=True,
    )

    actor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    old_stage: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    new_stage: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
