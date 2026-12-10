from datetime import datetime

from pydantic import BaseModel, ConfigDict


class StalledAlertResponse(BaseModel):
    application_id: int
    candidate_name: str
    candidate_email: str
    job_id: int
    job_title: str
    current_stage: str
    stage_entered_at: datetime
    days_in_stage: int

    model_config = ConfigDict(from_attributes=True)


class StalledAlertListResponse(BaseModel):
    total: int
    alerts: list[StalledAlertResponse]


class StalledAlertDismissResponse(BaseModel):
    message: str
    application_id: int
    stage_entered_at: datetime