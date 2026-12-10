
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.application import Application
from app.models.application_history import ApplicationHistory
from app.models.interview import Interview


def get_dashboard_data(db: Session):

    # Current date and week boundaries (UTC)
    now = datetime.now(timezone.utc)

    week_start = now.replace(
        hour=0, minute=0, second=0, microsecond=0
    ) - timedelta(days=now.weekday())

    next_week_start = week_start + timedelta(days=7)

    # Current month boundaries
    month_start = now.replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )

    if month_start.month == 12:
        next_month_start = month_start.replace(
            year=month_start.year + 1, month=1
        )
    else:
        next_month_start = month_start.replace(
            month=month_start.month + 1
        )

    # 1. Open positions
    open_positions = db.scalar(
        select(func.count(Job.id)).where(
            Job.status == "OPEN",
            Job.is_archived.is_(False)
        )
    ) or 0

    # 2. Active applications
    active_applications = db.scalar(
        select(func.count(Application.id)).where(
            Application.current_stage.not_in(["REJECTED", "HIRED"])
        )
    ) or 0

    # 3. Interviews scheduled this week
    interviews_this_week = db.scalar(
        select(func.count(Interview.id)).where(
            Interview.status == "SCHEDULED",
            Interview.scheduled_at >= week_start,
            Interview.scheduled_at < next_week_start
        )
    ) or 0

    # 4. Hires this month
    hires_this_month = db.scalar(
        select(
            func.count(
                func.distinct(ApplicationHistory.application_id)
            )
        ).where(
            ApplicationHistory.event_type == "STAGE_CHANGED",
            ApplicationHistory.new_stage == "HIRED",
            ApplicationHistory.created_at >= month_start,
            ApplicationHistory.created_at < next_month_start
        )
    ) or 0

    # 5. Application breakdown by job and stage
    breakdown_query = (
        select(
            Job.id.label("job_id"),
            Job.title.label("job_title"),
            Application.current_stage.label("stage"),
            func.count(Application.id).label("application_count")
        )
        .join(Application, Application.job_id == Job.id)
        .group_by(
            Job.id,
            Job.title,
            Application.current_stage
        )
        .order_by(Job.title, Application.current_stage)
    )

    breakdown_rows = db.execute(breakdown_query).all()

    job_stage_breakdown = [
        {
            "job_id": row.job_id,
            "job_title": row.job_title,
            "stage": row.stage,
            "application_count": row.application_count
        }
        for row in breakdown_rows
    ]

    
    # 6. Weekly applications over the last 13 weeks
    quarter_start = week_start - timedelta(weeks=12)

    week_expression = func.date_trunc(
        "week",
        func.timezone("UTC", Application.applied_at)
    )

    weekly_query = (
        select(
            week_expression.label("week_start"),
            func.count(Application.id).label("application_count")
        )
        .where(
            Application.applied_at >= quarter_start,
            Application.applied_at < next_week_start
        )
        .group_by(week_expression)
        .order_by(week_expression)
    )

    weekly_rows = db.execute(weekly_query).all()

    weekly_counts = {
        row.week_start.date(): row.application_count
        for row in weekly_rows
    }

    weekly_applications = []

    for week_number in range(13):
        current_week = (
            quarter_start + timedelta(weeks=week_number)
        ).date()

        weekly_applications.append({
            "week_start": current_week,
            "application_count": weekly_counts.get(current_week, 0)
        })

    return {
        "summary": {
            "open_positions": open_positions,
            "active_applications": active_applications,
            "interviews_this_week": interviews_this_week,
            "hires_this_month": hires_this_month
        },
        "job_stage_breakdown": job_stage_breakdown,
        "weekly_applications": weekly_applications
    }

