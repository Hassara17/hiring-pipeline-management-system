
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import require_roles

from app.models.application import Application
from app.models.application_history import ApplicationHistory
from app.models.interview import Interview
from app.models.interview_assignment import InterviewAssignment
from app.models.feedback import Feedback
from app.models.user import User

from app.schemas.application import ApplicationResponse
from app.schemas.interview import (
    InterviewerAssignmentCreate,
    InterviewerAssignmentResponse,
    FeedbackCreate,
    FeedbackResponse,
    InterviewCreate,
    InterviewUpdate,
    InterviewResponse,
)


# =========================================
# RECRUITER: INTERVIEW PANEL
# =========================================

router = APIRouter(
    prefix="/applications",
    tags=["Interview Panel"]
)


# -----------------------------------------
# ASSIGN INTERVIEWERS
# -----------------------------------------

@router.post(
    "/{application_id}/interviewers",
    response_model=list[InterviewerAssignmentResponse],
    status_code=status.HTTP_201_CREATED,
)
def assign_interviewers(
    application_id: int,
    assignment_data: InterviewerAssignmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    interviewer_ids = assignment_data.interviewer_ids

    if len(interviewer_ids) != len(set(interviewer_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate interviewer IDs are not allowed",
        )

    users = db.scalars(
        select(User).where(User.id.in_(interviewer_ids))
    ).all()

    users_by_id = {user.id: user for user in users}

    for interviewer_id in interviewer_ids:
        interviewer = users_by_id.get(interviewer_id)

        if not interviewer:
            raise HTTPException(
                status_code=404,
                detail=f"User {interviewer_id} not found",
            )

        if interviewer.role != "INTERVIEWER" or not interviewer.is_active:
            raise HTTPException(
                status_code=400,
                detail=f"User {interviewer_id} is not an active interviewer",
            )

    existing_ids = set(
        db.scalars(
            select(InterviewAssignment.interviewer_id).where(
                InterviewAssignment.application_id == application_id,
                InterviewAssignment.interviewer_id.in_(interviewer_ids),
            )
        ).all()
    )

    if existing_ids:
        raise HTTPException(
            status_code=409,
            detail=f"Already assigned interviewer IDs: {sorted(existing_ids)}",
        )

    created_assignments = []

    try:
        for interviewer_id in interviewer_ids:
            assignment = InterviewAssignment(
                application_id=application_id,
                interviewer_id=interviewer_id,
                assigned_by=current_user.id,
            )

            db.add(assignment)
            db.flush()

            history = ApplicationHistory(
                application_id=application_id,
                actor_id=current_user.id,
                event_type="INTERVIEWER_ASSIGNED",
                description=f"Interviewer {interviewer_id} assigned",
            )

            db.add(history)
            created_assignments.append(assignment)

        db.commit()

    except Exception:
        db.rollback()
        raise

    for assignment in created_assignments:
        db.refresh(assignment)

    return created_assignments


# -----------------------------------------
# VIEW ASSIGNED INTERVIEWERS
# -----------------------------------------

@router.get(
    "/{application_id}/interviewers",
    response_model=list[InterviewerAssignmentResponse],
)
def get_assigned_interviewers(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    return db.scalars(
        select(InterviewAssignment).where(
            InterviewAssignment.application_id == application_id
        ).order_by(InterviewAssignment.assigned_at.asc())
    ).all()


# -----------------------------------------
# REMOVE INTERVIEWER
# -----------------------------------------

@router.delete(
    "/{application_id}/interviewers/{interviewer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_interviewer(
    application_id: int,
    interviewer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    assignment = db.scalar(
        select(InterviewAssignment).where(
            InterviewAssignment.application_id == application_id,
            InterviewAssignment.interviewer_id == interviewer_id,
        )
    )

    if not assignment:
        raise HTTPException(
            status_code=404,
            detail="Interviewer assignment not found",
        )

    history = ApplicationHistory(
        application_id=application_id,
        actor_id=current_user.id,
        event_type="INTERVIEWER_REMOVED",
        description=f"Interviewer {interviewer_id} removed",
    )

    db.add(history)
    db.delete(assignment)
    db.commit()

    return None


# =========================================
# RECRUITER: INTERVIEW SCHEDULING
# =========================================


# -----------------------------------------
# SCHEDULE AN INTERVIEW
# -----------------------------------------

@router.post(
    "/{application_id}/interviews",
    response_model=InterviewResponse,
    status_code=status.HTTP_201_CREATED,
)
def schedule_interview(
    application_id: int,
    interview_data: InterviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    if application.current_stage in ("REJECTED", "HIRED"):
        raise HTTPException(
            status_code=400,
            detail="Cannot schedule an interview for a rejected or hired application",
        )

    if (
        interview_data.scheduled_at.tzinfo is None
        or interview_data.scheduled_at.utcoffset() is None
    ):
        raise HTTPException(
            status_code=422,
            detail="scheduled_at must include a timezone",
        )

    new_interview = Interview(
        application_id=application_id,
        scheduled_at=interview_data.scheduled_at,
        duration_minutes=interview_data.duration_minutes,
        interview_type=interview_data.interview_type,
        location=interview_data.location,
        meeting_link=interview_data.meeting_link,
        notes=interview_data.notes,
        status="SCHEDULED",
        created_by=current_user.id,
    )

    db.add(new_interview)
    db.commit()
    db.refresh(new_interview)

    return new_interview


# -----------------------------------------
# VIEW INTERVIEWS FOR AN APPLICATION
# -----------------------------------------

@router.get(
    "/{application_id}/interviews",
    response_model=list[InterviewResponse],
)
def get_application_interviews(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    return db.scalars(
        select(Interview)
        .where(Interview.application_id == application_id)
        .order_by(Interview.scheduled_at.asc())
    ).all()


# -----------------------------------------
# RESCHEDULE / UPDATE AN INTERVIEW
# -----------------------------------------

@router.patch(
    "/{application_id}/interviews/{interview_id}",
    response_model=InterviewResponse,
)
def update_interview(
    application_id: int,
    interview_id: int,
    interview_data: InterviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    interview = db.scalar(
        select(Interview).where(
            Interview.id == interview_id,
            Interview.application_id == application_id,
        )
    )

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="Interview not found for this application",
        )

    if interview.status != "SCHEDULED":
        raise HTTPException(
            status_code=400,
            detail="Only scheduled interviews can be updated",
        )

    updates = interview_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided",
        )

    for required_field in (
        "scheduled_at",
        "duration_minutes",
        "interview_type",
    ):
        if required_field in updates and updates[required_field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{required_field} cannot be null",
            )

    if "scheduled_at" in updates:
        scheduled_at = updates["scheduled_at"]

        if (
            scheduled_at.tzinfo is None
            or scheduled_at.utcoffset() is None
        ):
            raise HTTPException(
                status_code=422,
                detail="scheduled_at must include a timezone",
            )

    for field, value in updates.items():
        setattr(interview, field, value)

    db.commit()
    db.refresh(interview)

    return interview


# -----------------------------------------
# CANCEL AN INTERVIEW
# -----------------------------------------

@router.patch(
    "/{application_id}/interviews/{interview_id}/cancel",
    response_model=InterviewResponse,
)
def cancel_interview(
    application_id: int,
    interview_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER")),
):
    interview = db.scalar(
        select(Interview).where(
            Interview.id == interview_id,
            Interview.application_id == application_id,
        )
    )

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="Interview not found for this application",
        )

    if interview.status != "SCHEDULED":
        raise HTTPException(
            status_code=400,
            detail="Only scheduled interviews can be cancelled",
        )

    interview.status = "CANCELLED"

    db.commit()
    db.refresh(interview)

    return interview


# =========================================
# INTERVIEWER PORTAL
# =========================================

interviewer_router = APIRouter(
    prefix="/interviews",
    tags=["Interviewer Portal"],
)


# -----------------------------------------
# VIEW ASSIGNED APPLICATIONS
# -----------------------------------------

@interviewer_router.get(
    "/assigned-applications",
    response_model=list[ApplicationResponse],
)
def get_my_assigned_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("INTERVIEWER")),
):
    applications = db.scalars(
        select(Application)
        .join(
            InterviewAssignment,
            InterviewAssignment.application_id == Application.id,
        )
        .where(
            InterviewAssignment.interviewer_id == current_user.id
        )
        .order_by(Application.updated_at.desc())
    ).unique().all()

    return applications


# -----------------------------------------
# VIEW MY SCHEDULED INTERVIEWS
# -----------------------------------------

@interviewer_router.get(
    "/my-interviews",
    response_model=list[InterviewResponse],
)
def get_my_interviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("INTERVIEWER")),
):
    interviews = db.scalars(
        select(Interview)
        .join(
            InterviewAssignment,
            InterviewAssignment.application_id == Interview.application_id,
        )
        .where(
            InterviewAssignment.interviewer_id == current_user.id
        )
        .order_by(Interview.scheduled_at.asc())
    ).unique().all()

    return interviews


# =========================================
# INTERVIEWER: SUBMIT FEEDBACK
# =========================================

@router.post(
    "/{application_id}/feedback",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_feedback(
    application_id: int,
    feedback_data: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("INTERVIEWER")),
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    assignment = db.scalar(
        select(InterviewAssignment).where(
            InterviewAssignment.application_id == application_id,
            InterviewAssignment.interviewer_id == current_user.id,
        )
    )

    if not assignment:
        raise HTTPException(
            status_code=403,
            detail="You are not assigned to this application",
        )

    existing_feedback = db.scalar(
        select(Feedback).where(
            Feedback.application_id == application_id,
            Feedback.interviewer_id == current_user.id,
        )
    )

    if existing_feedback:
        raise HTTPException(
            status_code=409,
            detail="You have already submitted feedback for this application",
        )

    new_feedback = Feedback(
        application_id=application_id,
        interviewer_id=current_user.id,
        rating=feedback_data.rating,
        comments=feedback_data.comments,
    )

    db.add(new_feedback)
    db.flush()

    history = ApplicationHistory(
        application_id=application_id,
        actor_id=current_user.id,
        event_type="FEEDBACK_SUBMITTED",
        description=f"Interviewer {current_user.id} submitted feedback",
    )

    db.add(history)
    db.commit()
    db.refresh(new_feedback)

    return new_feedback
