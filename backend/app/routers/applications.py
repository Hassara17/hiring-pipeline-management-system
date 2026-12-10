
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.application import Application
from app.models.application_history import ApplicationHistory
from app.models.job import Job
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    RejectApplicationRequest,
    MoveApplicationRequest,
    PaginatedApplicationResponse,
    BulkApplicationActionRequest,
    BulkApplicationActionResponse
)
from app.dependencies.auth import require_roles
from datetime import datetime, timezone
from math import ceil
from typing import Literal

from sqlalchemy import select, func, or_, case
import csv
import io

from fastapi.responses import StreamingResponse


router = APIRouter(
    prefix="/applications",
    tags=["Applications"]
)


# 1. Create a new application
@router.post(
    "/",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_application(
    application_data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    # Verify that the job opening exists
    job = db.get(Job, application_data.job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job opening not found"
        )

    # New applications are allowed only for active openings
    if job.is_archived or job.status != "OPEN":
        raise HTTPException(
            status_code=400,
            detail="Cannot add an application to a closed or archived job"
        )

    new_application = Application(
        job_id=application_data.job_id,
        candidate_name=application_data.candidate_name,
        candidate_email=str(application_data.candidate_email),
        source=application_data.source,
        notes=application_data.notes,
        current_stage="APPLIED"
    )

    db.add(new_application)
    db.flush()

    # Record application creation in immutable history
    history = ApplicationHistory(
        application_id=new_application.id,
        actor_id=current_user.id,
        event_type="APPLICATION_CREATED",
        old_stage=None,
        new_stage="APPLIED",
        description="Application created"
    )

    db.add(history)
    db.commit()
    db.refresh(new_application)

    return new_application


# 2. View applications, optionally filtered by job opening

@router.get(
    "/",
    response_model=PaginatedApplicationResponse,
)
def get_applications(
    search: str | None = Query(default=None, min_length=1),
    job_id: int | None = Query(default=None, gt=0),
    stage: str | None = Query(
        default=None,
        pattern="^(APPLIED|SCREENING|INTERVIEW|OFFER|HIRED|REJECTED)$",
    ),
    source: str | None = Query(default=None),
    sort_by: Literal["applied_at", "stage", "updated_at"] = "applied_at",
    sort_order: Literal["asc", "desc"] = "desc",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    query = select(Application)

    # Search candidate name or email
    if search:
        search_term = f"%{search.strip()}%"
        query = query.where(
            or_(
                Application.candidate_name.ilike(search_term),
                Application.candidate_email.ilike(search_term),
            )
        )

    # Filter by job opening
    if job_id is not None:
        query = query.where(Application.job_id == job_id)

    # Filter by pipeline stage
    if stage:
        query = query.where(Application.current_stage == stage)

    # Filter by source
    if source:
        query = query.where(
            Application.source.ilike(f"%{source.strip()}%")
        )

    # Count matching records before pagination
    total = db.scalar(
        select(func.count()).select_from(
            query.order_by(None).subquery()
        )
    ) or 0

    # Sorting
    if sort_by == "stage":
        stage_order = case(
            (Application.current_stage == "APPLIED", 1),
            (Application.current_stage == "SCREENING", 2),
            (Application.current_stage == "INTERVIEW", 3),
            (Application.current_stage == "OFFER", 4),
            (Application.current_stage == "HIRED", 5),
            (Application.current_stage == "REJECTED", 6),
            else_=7,
        )
        order_column = stage_order
    else:
        order_column = getattr(Application, sort_by)

    if sort_order == "desc":
        query = query.order_by(order_column.desc())
    else:
        query = query.order_by(order_column.asc())

    # Pagination
    offset = (page - 1) * page_size

    applications = db.scalars(
        query.offset(offset).limit(page_size)
    ).all()

    total_pages = ceil(total / page_size) if total else 0

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "results": applications,
    }

# 3. View a specific application
@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return application


# 4. Update application details
@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse
)
def update_application(
    application_id: int,
    application_data: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    updates = application_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    if "candidate_name" in updates and updates["candidate_name"] is None:
        raise HTTPException(
            status_code=422,
            detail="Candidate name cannot be null"
        )

    if "candidate_email" in updates and updates["candidate_email"] is None:
        raise HTTPException(
            status_code=422,
            detail="Candidate email cannot be null"
        )

    for field, value in updates.items():
        if field == "candidate_email":
            value = str(value)

        setattr(application, field, value)

    db.commit()
    db.refresh(application)

    return application


# Pipeline stages in their required order
PIPELINE_STAGES = [
    "APPLIED",
    "SCREENING",
    "INTERVIEW",
    "OFFER",
    "HIRED"
]


# Helper function to fetch and lock an application
def get_application_for_update(
    application_id: int,
    db: Session
):
    application = db.scalar(
        select(Application)
        .where(Application.id == application_id)
        .with_for_update()
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return application


# 5. Advance application to the next stage
@router.post("/{application_id}/advance",
             response_model=ApplicationResponse)
def advance_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    application = get_application_for_update(application_id, db)

    if application.current_stage == "REJECTED":
        raise HTTPException(
            status_code=400,
            detail="Rejected applications must be reinstated before progression"
        )

    if application.current_stage == "HIRED":
        raise HTTPException(
            status_code=400,
            detail="Application has already reached the final stage"
        )

    current_index = PIPELINE_STAGES.index(
        application.current_stage
    )

    old_stage = application.current_stage
    new_stage = PIPELINE_STAGES[current_index + 1]

    application.current_stage = new_stage
    application.stage_entered_at = datetime.now(timezone.utc)

    history = ApplicationHistory(
        application_id=application.id,
        actor_id=current_user.id,
        event_type="STAGE_CHANGED",
        old_stage=old_stage,
        new_stage=new_stage,
        description=f"Application advanced from {old_stage} to {new_stage}"
    )

    db.add(history)
    db.commit()
    db.refresh(application)

    return application


# 6. Reject an application
@router.post("/{application_id}/reject",
             response_model=ApplicationResponse)
def reject_application(
    application_id: int,
    rejection_data: RejectApplicationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    application = get_application_for_update(application_id, db)

    if application.current_stage == "REJECTED":
        raise HTTPException(
            status_code=400,
            detail="Application is already rejected"
        )

    old_stage = application.current_stage

    application.rejected_from_stage = old_stage
    application.current_stage = "REJECTED"
    application.stage_entered_at = datetime.now(timezone.utc)

    description = "Application rejected"

    if rejection_data.reason:
        description += f": {rejection_data.reason}"

    history = ApplicationHistory(
        application_id=application.id,
        actor_id=current_user.id,
        event_type="APPLICATION_REJECTED",
        old_stage=old_stage,
        new_stage="REJECTED",
        description=description
    )

    db.add(history)
    db.commit()
    db.refresh(application)

    return application


# 7. Reinstate a rejected application
@router.post("/{application_id}/reinstate",
             response_model=ApplicationResponse)
def reinstate_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    application = get_application_for_update(application_id, db)

    if application.current_stage != "REJECTED":
        raise HTTPException(
            status_code=400,
            detail="Only rejected applications can be reinstated"
        )

    previous_stage = application.rejected_from_stage

    if previous_stage not in PIPELINE_STAGES:
        raise HTTPException(
            status_code=400,
            detail="Previous application stage is invalid"
        )

    application.current_stage = previous_stage
    application.rejected_from_stage = None
    application.stage_entered_at = datetime.now(timezone.utc)

    history = ApplicationHistory(
        application_id=application.id,
        actor_id=current_user.id,
        event_type="APPLICATION_REINSTATED",
        old_stage="REJECTED",
        new_stage=previous_stage,
        description=f"Application reinstated to {previous_stage}"
    )

    db.add(history)
    db.commit()
    db.refresh(application)

    return application



@router.post("/{application_id}/move",
             response_model=ApplicationResponse)
def move_application(
    application_id: int,
    move_data: MoveApplicationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    application = get_application_for_update(application_id, db)

    if application.current_stage == "REJECTED":
        raise HTTPException(
            status_code=400,
            detail="Reinstate the rejected application before moving it"
        )

    if application.current_stage == "HIRED":
        raise HTTPException(
            status_code=400,
            detail="Application has already reached the final stage"
        )

    current_index = PIPELINE_STAGES.index(application.current_stage)
    expected_stage = PIPELINE_STAGES[current_index + 1]

    if move_data.target_stage != expected_stage:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Invalid stage transition. "
                f"Application can only move from "
                f"{application.current_stage} to {expected_stage}."
            )
        )

    old_stage = application.current_stage
    application.current_stage = expected_stage
    application.stage_entered_at = datetime.now(timezone.utc)

    db.add(ApplicationHistory(
        application_id=application.id,
        actor_id=current_user.id,
        event_type="STAGE_CHANGED",
        old_stage=old_stage,
        new_stage=expected_stage,
        description=f"Application moved from {old_stage} to {expected_stage}"
    ))

    db.commit()
    db.refresh(application)

    return application


@router.post(
    "/bulk-action",
    response_model=BulkApplicationActionResponse,
)
def bulk_application_action(
    action_data: BulkApplicationActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    results = []

    pipeline_stages = [
        "APPLIED",
        "SCREENING",
        "INTERVIEW",
        "OFFER",
        "HIRED",
    ]

    for application_id in action_data.application_ids:

        application = db.scalar(
            select(Application)
            .where(Application.id == application_id)
            .with_for_update()
        )

        if not application:
            results.append({
                "application_id": application_id,
                "success": False,
                "message": "Application not found",
                "current_stage": None,
            })
            continue

        if action_data.action == "ADVANCE":

            if application.current_stage == "REJECTED":
                results.append({
                    "application_id": application_id,
                    "success": False,
                    "message": (
                        "Rejected applications must be reinstated "
                        "before progression"
                    ),
                    "current_stage": application.current_stage,
                })
                continue

            if application.current_stage == "HIRED":
                results.append({
                    "application_id": application_id,
                    "success": False,
                    "message": "Application has already reached HIRED stage",
                    "current_stage": application.current_stage,
                })
                continue

            current_index = pipeline_stages.index(
                application.current_stage
            )

            old_stage = application.current_stage
            new_stage = pipeline_stages[current_index + 1]

            application.current_stage = new_stage
            application.stage_entered_at = datetime.now(timezone.utc)

            history = ApplicationHistory(
                application_id=application.id,
                actor_id=current_user.id,
                event_type="STAGE_CHANGED",
                old_stage=old_stage,
                new_stage=new_stage,
                description="Application advanced through bulk action",
            )

            db.add(history)

            results.append({
                "application_id": application_id,
                "success": True,
                "message": "Application advanced successfully",
                "current_stage": new_stage,
            })

        elif action_data.action == "REJECT":

            if application.current_stage == "REJECTED":
                results.append({
                    "application_id": application_id,
                    "success": False,
                    "message": "Application is already rejected",
                    "current_stage": application.current_stage,
                })
                continue

            old_stage = application.current_stage

            application.rejected_from_stage = old_stage
            application.current_stage = "REJECTED"
            application.stage_entered_at = datetime.now(timezone.utc)

            history = ApplicationHistory(
                application_id=application.id,
                actor_id=current_user.id,
                event_type="APPLICATION_REJECTED",
                old_stage=old_stage,
                new_stage="REJECTED",
                description=(
                    action_data.reason
                    or "Application rejected through bulk action"
                ),
            )

            db.add(history)

            results.append({
                "application_id": application_id,
                "success": True,
                "message": "Application rejected successfully",
                "current_stage": "REJECTED",
            })

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Bulk action could not be saved. No changes were committed.",
        )

    succeeded = sum(1 for result in results if result["success"])
    failed = len(results) - succeeded

    return {
        "total": len(results),
        "succeeded": succeeded,
        "failed": failed,
        "results": results,
    }



@router.get("/export/csv")
def export_applications_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    applications = db.scalars(
        select(Application)
        .where(
            Application.current_stage.not_in(["REJECTED", "HIRED"])
        )
        .order_by(Application.applied_at.desc())
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Application ID",
        "Candidate Name",
        "Candidate Email",
        "Job ID",
        "Job Title",
        "Source",
        "Current Stage",
        "Applied At",
        "Last Updated",
    ])

    for application in applications:
        job = db.get(Job, application.job_id)

        writer.writerow([
            application.id,
            application.candidate_name,
            application.candidate_email,
            application.job_id,
            job.title if job else "",
            application.source or "",
            application.current_stage,
            application.applied_at.isoformat(),
            application.updated_at.isoformat(),
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": (
                'attachment; filename="open_applications.csv"'
            )
        },
    )



