
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal
from pydantic import field_validator

class ApplicationCreate(BaseModel):
    job_id: int = Field(gt=0)
    candidate_name: str = Field(min_length=2, max_length=150)
    candidate_email: EmailStr
    source: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    candidate_name: str | None = Field(
        default=None, min_length=2, max_length=150
    )
    candidate_email: EmailStr | None = None
    source: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    candidate_name: str
    candidate_email: EmailStr
    source: str | None
    notes: str | None
    current_stage: str
    rejected_from_stage: str | None
    applied_at: datetime
    stage_entered_at: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)



class RejectApplicationRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


class MoveApplicationRequest(BaseModel):
    target_stage: Literal[
        "APPLIED",
        "SCREENING",
        "INTERVIEW",
        "OFFER",
        "HIRED"
    ]


class PaginatedApplicationResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    results: list[ApplicationResponse]


class BulkApplicationActionRequest(BaseModel):
    application_ids: list[int] = Field(min_length=1)
    action: Literal["ADVANCE", "REJECT"]
    reason: str | None = Field(default=None, max_length=500)

    @field_validator("application_ids")
    @classmethod
    def validate_application_ids(cls, value):
        if any(application_id <= 0 for application_id in value):
            raise ValueError("Application IDs must be positive integers")

        if len(value) != len(set(value)):
            raise ValueError("Duplicate application IDs are not allowed")

        return value


class BulkApplicationResult(BaseModel):
    application_id: int
    success: bool
    message: str
    current_stage: str | None = None


class BulkApplicationActionResponse(BaseModel):
    total: int
    succeeded: int
    failed: int
    results: list[BulkApplicationResult]

