
from datetime import datetime, timezone

from app.models.user import User
from app.models.interview import Interview
from app.core.security import hash_password, create_access_token


def create_user(db_session, email, role):
    user = User(
        full_name=f"Test {role.title()}",
        email=email,
        password_hash=hash_password("TestPass@123"),
        role=role,
        is_active=True,
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def get_auth_headers(user):
    token = create_access_token(user.id)
    return {"Authorization": f"Bearer {token}"}


def create_job(client, headers, title="Software Engineer"):
    response = client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": title,
            "department": "Engineering",
            "description": "Dashboard test job",
            "status": "OPEN",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def create_application(client, headers, job_id, name, email):
    response = client.post(
        "/applications/",
        headers=headers,
        json={
            "job_id": job_id,
            "candidate_name": name,
            "candidate_email": email,
            "source": "LinkedIn",
            "notes": "Dashboard test",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_dashboard_returns_zero_counts_for_empty_database(client, db_session):
    recruiter = create_user(
        db_session,
        "dashboard_empty@example.com",
        "RECRUITER",
    )

    response = client.get(
        "/dashboard/",
        headers=get_auth_headers(recruiter),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["summary"] == {
        "open_positions": 0,
        "active_applications": 0,
        "interviews_this_week": 0,
        "hires_this_month": 0,
    }

    assert data["job_stage_breakdown"] == []

    assert len(data["weekly_applications"]) == 13

    assert all(
        item["application_count"] == 0
        for item in data["weekly_applications"]
    )


def test_dashboard_returns_correct_summary_and_breakdown(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "dashboard_summary@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    job_id = create_job(client, headers)

    archived_job_id = create_job(
        client,
        headers,
        "Archived Engineer",
    )

    archive_response = client.patch(
        f"/jobs/{archived_job_id}/archive",
        headers=headers,
    )

    assert archive_response.status_code == 200

    active_id = create_application(
        client,
        headers,
        job_id,
        "Active Candidate",
        "dashboard_active@example.com",
    )

    rejected_id = create_application(
        client,
        headers,
        job_id,
        "Rejected Candidate",
        "dashboard_rejected@example.com",
    )

    hired_id = create_application(
        client,
        headers,
        job_id,
        "Hired Candidate",
        "dashboard_hired@example.com",
    )

    # Reject one application.
    reject_response = client.post(
        f"/applications/{rejected_id}/reject",
        headers=headers,
        json={"reason": "Not suitable"},
    )

    assert reject_response.status_code == 200

    # Advance one application through the pipeline to HIRED.
    for _ in range(4):
        advance_response = client.post(
            f"/applications/{hired_id}/advance",
            headers=headers,
        )

        assert advance_response.status_code == 200

    # Create an interview scheduled this week.
    interview = Interview(
        application_id=active_id,
        scheduled_at=datetime.now(timezone.utc),
        duration_minutes=60,
        interview_type="TECHNICAL",
        status="SCHEDULED",
        created_by=recruiter.id,
    )

    db_session.add(interview)
    db_session.commit()

    response = client.get(
        "/dashboard/",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()
    summary = data["summary"]

    assert summary["open_positions"] == 1
    assert summary["active_applications"] == 1
    assert summary["interviews_this_week"] == 1
    assert summary["hires_this_month"] == 1

    breakdown = {
        item["stage"]: item["application_count"]
        for item in data["job_stage_breakdown"]
    }

    assert breakdown["APPLIED"] == 1
    assert breakdown["REJECTED"] == 1
    assert breakdown["HIRED"] == 1

    assert len(data["job_stage_breakdown"]) == 3


def test_dashboard_returns_thirteen_weeks_of_application_data(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "dashboard_weekly@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    create_application(
        client,
        headers,
        job_id,
        "Weekly Candidate One",
        "weekly_one@example.com",
    )

    create_application(
        client,
        headers,
        job_id,
        "Weekly Candidate Two",
        "weekly_two@example.com",
    )

    response = client.get(
        "/dashboard/",
        headers=headers,
    )

    assert response.status_code == 200

    weekly_data = response.json()["weekly_applications"]

    assert len(weekly_data) == 13

    assert sum(
        item["application_count"]
        for item in weekly_data
    ) == 2

    current_week_count = next(
        item["application_count"]
        for item in weekly_data
        if item["week_start"]
        == (
            datetime.now(timezone.utc)
            .replace(hour=0, minute=0, second=0, microsecond=0)
            .date()
        ).isoformat()
        if datetime.now(timezone.utc).weekday() == 0
    ) if datetime.now(timezone.utc).weekday() == 0 else None

    # Both applications should appear in the current week's bucket.
    if current_week_count is not None:
        assert current_week_count == 2


def test_dashboard_rejects_interviewer(client, db_session):
    interviewer = create_user(
        db_session,
        "dashboard_interviewer@example.com",
        "INTERVIEWER",
    )

    response = client.get(
        "/dashboard/",
        headers=get_auth_headers(interviewer),
    )

    assert response.status_code == 403


def test_dashboard_rejects_unauthenticated_request(client):
    response = client.get("/dashboard/")

    assert response.status_code == 401
