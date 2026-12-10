
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.dependencies.auth import require_roles
from app.schemas.user import InterviewerResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get(
    "/interviewers",
    response_model=list[InterviewerResponse]
)
def get_interviewers(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    return (
        db.query(User)
        .filter(
            User.role == "INTERVIEWER",
            User.is_active == True
        )
        .order_by(User.full_name.asc())
        .all()
    )
