
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.application import Application
from app.models.job import Job
from app.models.stalled_alert_dismissal import StalledAlertDismissal
from app.schemas.alert import (
    StalledAlertListResponse,
    StalledAlertResponse,
    StalledAlertDismissResponse,
)

router = APIRouter(prefix="/alerts", tags=["Stalled Alerts"])


@router.get("/stalled", response_model=StalledAlertListResponse)
def get_stalled_alerts(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("RECRUITER")),
):
    now = datetime.now(timezone.utc)
    threshold = now - timedelta(days=10)

    query = (
        select(Application, Job.title)
        .join(Job, Application.job_id == Job.id)
        .where(
            Application.current_stage.notin_(["REJECTED", "HIRED"]),
            Application.stage_entered_at <= threshold,
            Job.is_archived.is_(False),
        )
        .order_by(Application.stage_entered_at.asc())
    )

    rows = db.execute(query).all()

    alerts = []

    for application, job_title in rows:
        dismissal = db.scalar(
            select(StalledAlertDismissal).where(
                StalledAlertDismissal.application_id == application.id,
                StalledAlertDismissal.stage_entered_at
                == application.stage_entered_at,
            )
        )

        if dismissal:
            continue

        days_in_stage = (now - application.stage_entered_at).days

        alerts.append(
            StalledAlertResponse(
                application_id=application.id,
                candidate_name=application.candidate_name,
                candidate_email=application.candidate_email,
                job_id=application.job_id,
                job_title=job_title,
                current_stage=application.current_stage,
                stage_entered_at=application.stage_entered_at,
                days_in_stage=days_in_stage,
            )
        )

    return StalledAlertListResponse(
        total=len(alerts),
        alerts=alerts,
    )


@router.post(
    "/stalled/{application_id}/dismiss",
    response_model=StalledAlertDismissResponse,
)
def dismiss_stalled_alert(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("RECRUITER")),
):
    now = datetime.now(timezone.utc)
    threshold = now - timedelta(days=10)

    application = db.scalar(
        select(Application)
        .where(Application.id == application_id)
        .with_for_update()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    if application.current_stage in ["REJECTED", "HIRED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This application is not in an active pipeline stage",
        )

    if application.stage_entered_at > threshold:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This application is not stalled yet",
        )

    existing = db.scalar(
        select(StalledAlertDismissal).where(
            StalledAlertDismissal.application_id == application.id,
            StalledAlertDismissal.stage_entered_at
            == application.stage_entered_at,
        )
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This stalled alert has already been dismissed",
        )

    dismissal = StalledAlertDismissal(
        application_id=application.id,
        stage_entered_at=application.stage_entered_at,
        dismissed_by=current_user.id,
        dismissed_at=now,
    )

    db.add(dismissal)
    db.commit()

    return StalledAlertDismissResponse(
        message="Stalled alert dismissed successfully",
        application_id=application.id,
        stage_entered_at=application.stage_entered_at,
    )
