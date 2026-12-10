
from datetime import date

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    open_positions: int
    active_applications: int
    interviews_this_week: int
    hires_this_month: int


class JobStageBreakdown(BaseModel):
    job_id: int
    job_title: str
    stage: str
    application_count: int


class WeeklyApplicationCount(BaseModel):
    week_start: date
    application_count: int


class DashboardResponse(BaseModel):
    summary: DashboardSummary
    job_stage_breakdown: list[JobStageBreakdown]
    weekly_applications: list[WeeklyApplicationCount]
