
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import require_roles

from app.models.application import Application
from app.models.application_history import ApplicationHistory
from app.models.interview_assignment import InterviewAssignment
from app.models.feedback import Feedback
from app.models.user import User

from app.schemas.history import ApplicationHistoryResponse


router = APIRouter(
    prefix="/applications",
    tags=["Application History"],
)


@router.get(
    "/{application_id}/history",
    response_model=list[ApplicationHistoryResponse],
)
def get_application_history(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("RECRUITER", "INTERVIEWER")
    ),
):
    # Verify that the application exists.
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    # Interviewers can only view history of assigned applications.
    if current_user.role == "INTERVIEWER":
        assignment = db.scalar(
            select(InterviewAssignment.id).where(
                InterviewAssignment.application_id == application_id,
                InterviewAssignment.interviewer_id == current_user.id,
            )
        )

        if assignment is None:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this application",
            )

    # Fetch history along with actor details and optional feedback.
    results = db.execute(
        select(
            ApplicationHistory,
            User.full_name,
            User.email,
            Feedback.rating,
            Feedback.comments,
        )
        .join(
            User,
            User.id == ApplicationHistory.actor_id,
        )
        .outerjoin(
            Feedback,
            and_(
                Feedback.application_id == ApplicationHistory.application_id,
                Feedback.interviewer_id == ApplicationHistory.actor_id,
            ),
        )
        .where(
            ApplicationHistory.application_id == application_id
        )
        .order_by(
            ApplicationHistory.created_at.asc(),
            ApplicationHistory.id.asc(),
        )
    ).all()

    history_response = []

    for history, actor_name, actor_email, rating, comments in results:
        is_feedback_event = (
            history.event_type == "FEEDBACK_SUBMITTED"
        )

        history_response.append(
            ApplicationHistoryResponse(
                id=history.id,
                application_id=history.application_id,
                actor_id=history.actor_id,
                actor_name=actor_name,
                actor_email=actor_email,
                event_type=history.event_type,
                old_stage=history.old_stage,
                new_stage=history.new_stage,
                description=history.description,
                created_at=history.created_at,
                feedback_rating=rating if is_feedback_event else None,
                feedback_comments=comments if is_feedback_event else None,
            )
        )

    return history_response
