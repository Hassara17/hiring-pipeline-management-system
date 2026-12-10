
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


class Application(Base):
    __tablename__ = "applications"

    __table_args__ = (
        CheckConstraint(
            "current_stage IN "
            "('APPLIED', 'SCREENING', 'INTERVIEW', 'OFFER', 'HIRED', 'REJECTED')",
            name="ck_applications_valid_stage",
        ),
        CheckConstraint(
            "rejected_from_stage IS NULL OR "
            "rejected_from_stage IN "
            "('APPLIED', 'SCREENING', 'INTERVIEW', 'OFFER')",
            name="ck_applications_valid_rejected_stage",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    job_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("jobs.id"),
        nullable=False,
        index=True,
    )

    candidate_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    candidate_email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    current_stage: Mapped[str] = mapped_column(
        String(20),
        default="APPLIED",
        nullable=False,
        index=True,
    )

    rejected_from_stage: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    stage_entered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<Application(id={self.id}, "
            f"candidate='{self.candidate_name}', "
            f"stage='{self.current_stage}')>"
        )
