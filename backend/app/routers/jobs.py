
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.job import Job
from app.models.user import User
from app.schemas.job import JobCreate, JobUpdate, JobResponse
from app.dependencies.auth import get_current_user, require_roles

router = APIRouter(prefix="/jobs", tags=["Job Openings"])


# Recruiter: create a job opening
@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED
)
def create_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    new_job = Job(
        title=job_data.title,
        department=job_data.department,
        description=job_data.description,
        status=job_data.status,
        is_archived=False,
        created_by=current_user.id
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return new_job


# Recruiter: view all job openings
# Interviewer: view only non-archived job openings


@router.get("/", response_model=list[JobResponse])
def get_jobs(
    include_archived: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Job)

    # Only recruiters can view archived jobs
    if include_archived:
        if current_user.role != "RECRUITER":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only recruiters can view archived jobs"
            )
    else:
        query = query.where(Job.is_archived.is_(False))

    return db.scalars(
        query.order_by(Job.created_at.desc())
    ).all()

# Recruiter: edit a job opening
@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_data: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    job = db.get(Job, job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job opening not found")

    updates = job_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)

    return job


# Recruiter: archive a job opening
@router.patch("/{job_id}/archive", response_model=JobResponse)
def archive_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    job = db.get(Job, job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job opening not found")

    job.is_archived = True

    db.commit()
    db.refresh(job)

    return job


# Recruiter: restore an archived job
@router.patch("/{job_id}/restore", response_model=JobResponse)
def restore_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("RECRUITER"))
):
    job = db.get(Job, job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job opening not found")

    job.is_archived = False

    db.commit()
    db.refresh(job)

    return job
