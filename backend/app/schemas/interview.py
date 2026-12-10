
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


# -----------------------------------------
# INTERVIEWER ASSIGNMENT
# -----------------------------------------

class InterviewerAssignmentCreate(BaseModel):
    interviewer_ids: list[int] = Field(min_length=1)


class InterviewerAssignmentResponse(BaseModel):
    id: int
    application_id: int
    interviewer_id: int
    assigned_by: int
    assigned_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -----------------------------------------
# INTERVIEW FEEDBACK
# -----------------------------------------

class FeedbackCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comments: str = Field(min_length=1, max_length=5000)


class FeedbackResponse(BaseModel):
    id: int
    application_id: int
    interviewer_id: int
    rating: int
    comments: str
    submitted_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -----------------------------------------
# SCHEDULE AN INTERVIEW
# -----------------------------------------

class InterviewCreate(BaseModel):
    scheduled_at: datetime
    duration_minutes: int = Field(default=60, gt=0)

    interview_type: Literal[
        "TECHNICAL",
        "HR",
        "MANAGERIAL",
        "OTHER"
    ]

    location: str | None = Field(default=None, max_length=255)
    meeting_link: str | None = Field(default=None, max_length=500)
    notes: str | None = None


# -----------------------------------------
# UPDATE / RESCHEDULE AN INTERVIEW
# -----------------------------------------

class InterviewUpdate(BaseModel):
    scheduled_at: datetime | None = None

    duration_minutes: int | None = Field(
        default=None,
        gt=0
    )

    interview_type: Literal[
        "TECHNICAL",
        "HR",
        "MANAGERIAL",
        "OTHER"
    ] | None = None

    location: str | None = Field(default=None, max_length=255)
    meeting_link: str | None = Field(default=None, max_length=500)
    notes: str | None = None


# -----------------------------------------
# INTERVIEW RESPONSE
# -----------------------------------------

class InterviewResponse(BaseModel):
    id: int
    application_id: int
    scheduled_at: datetime
    duration_minutes: int
    interview_type: str
    location: str | None
    meeting_link: str | None
    notes: str | None
    status: str
    created_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
