
from datetime import datetime, timedelta, timezone

from app.core.security import hash_password, create_access_token
from app.models.user import User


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

    return {
        "Authorization": f"Bearer {token}"
    }


def create_open_job(client, recruiter_headers):
    response = client.post(
        "/jobs/",
        headers=recruiter_headers,
        json={
            "title": "Software Engineer",
            "department": "Engineering",
            "description": "Interview scheduling test job",
            "status": "OPEN",
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def create_application(client, recruiter_headers):
    job_id = create_open_job(client, recruiter_headers)

    response = client.post(
        "/applications/",
        headers=recruiter_headers,
        json={
            "job_id": job_id,
            "candidate_name": "Test Candidate",
            "candidate_email": "candidate@example.com",
            "source": "LinkedIn",
            "notes": "Interview scheduling test",
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def create_interview(client, recruiter_headers, application_id):
    scheduled_at = (
        datetime.now(timezone.utc) + timedelta(days=2)
    ).isoformat()

    response = client.post(
        f"/applications/{application_id}/interviews",
        headers=recruiter_headers,
        json={
            "scheduled_at": scheduled_at,
            "duration_minutes": 60,
            "interview_type": "TECHNICAL",
            "location": "JMI Campus",
            "meeting_link": None,
            "notes": "Technical interview",
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_recruiter_can_schedule_interview(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "schedule_recruiter@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        headers,
    )

    scheduled_at = (
        datetime.now(timezone.utc) + timedelta(days=2)
    ).isoformat()

    response = client.post(
        f"/applications/{application_id}/interviews",
        headers=headers,
        json={
            "scheduled_at": scheduled_at,
            "duration_minutes": 60,
            "interview_type": "TECHNICAL",
            "location": "JMI Campus",
            "meeting_link": None,
            "notes": "First technical round",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["application_id"] == application_id
    assert data["duration_minutes"] == 60
    assert data["interview_type"] == "TECHNICAL"
    assert data["status"] == "SCHEDULED"
    assert data["location"] == "JMI Campus"


def test_recruiter_can_view_scheduled_interviews(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "view_schedule_recruiter@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        headers,
    )

    interview_id = create_interview(
        client,
        headers,
        application_id,
    )

    response = client.get(
        f"/applications/{application_id}/interviews",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == interview_id
    assert data[0]["status"] == "SCHEDULED"


def test_recruiter_can_reschedule_interview(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "reschedule_recruiter@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        headers,
    )

    interview_id = create_interview(
        client,
        headers,
        application_id,
    )

    new_scheduled_at = (
        datetime.now(timezone.utc) + timedelta(days=5)
    ).isoformat()

    response = client.patch(
        f"/applications/{application_id}/interviews/{interview_id}",
        headers=headers,
        json={
            "scheduled_at": new_scheduled_at,
            "duration_minutes": 90,
            "location": "Online",
            "meeting_link": "https://meet.example.com/test",
            "notes": "Rescheduled technical interview",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == interview_id
    assert data["duration_minutes"] == 90
    assert data["location"] == "Online"
    assert data["meeting_link"] == "https://meet.example.com/test"
    assert data["notes"] == "Rescheduled technical interview"
    assert data["status"] == "SCHEDULED"


def test_recruiter_can_cancel_interview(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "cancel_recruiter@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        headers,
    )

    interview_id = create_interview(
        client,
        headers,
        application_id,
    )

    response = client.patch(
        f"/applications/{application_id}/interviews/{interview_id}/cancel",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_cancelled_interview_cannot_be_rescheduled(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "cancel_reschedule_recruiter@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        headers,
    )

    interview_id = create_interview(
        client,
        headers,
        application_id,
    )

    cancel_response = client.patch(
        f"/applications/{application_id}/interviews/{interview_id}/cancel",
        headers=headers,
    )

    assert cancel_response.status_code == 200

    response = client.patch(
        f"/applications/{application_id}/interviews/{interview_id}",
        headers=headers,
        json={
            "scheduled_at": (
                datetime.now(timezone.utc) + timedelta(days=7)
            ).isoformat(),
        },
    )

    assert response.status_code in (400, 409)


def test_cancelled_interview_cannot_be_cancelled_again(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "double_cancel_recruiter@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        headers,
    )

    interview_id = create_interview(
        client,
        headers,
        application_id,
    )

    first_response = client.patch(
        f"/applications/{application_id}/interviews/{interview_id}/cancel",
        headers=headers,
    )

    assert first_response.status_code == 200

    second_response = client.patch(
        f"/applications/{application_id}/interviews/{interview_id}/cancel",
        headers=headers,
    )

    assert second_response.status_code in (400, 409)


def test_interviewer_can_view_assigned_interview_schedule(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "assign_schedule_recruiter@example.com",
        "RECRUITER",
    )

    interviewer = create_user(
        db_session,
        "schedule_interviewer@example.com",
        "INTERVIEWER",
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    application_id = create_application(
        client,
        recruiter_headers,
    )

    interview_id = create_interview(
        client,
        recruiter_headers,
        application_id,
    )

    assignment_response = client.post(
        f"/applications/{application_id}/interviewers",
        headers=recruiter_headers,
        json={
            "interviewer_ids": [interviewer.id],
        },
    )

    assert assignment_response.status_code == 201

    response = client.get(
        "/interviews/my-interviews",
        headers=interviewer_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == interview_id
    assert data[0]["application_id"] == application_id


def test_interviewer_cannot_access_recruiter_scheduling_endpoints(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "restricted_schedule_recruiter@example.com",
        "RECRUITER",
    )

    interviewer = create_user(
        db_session,
        "restricted_schedule_interviewer@example.com",
        "INTERVIEWER",
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    application_id = create_application(
        client,
        recruiter_headers,
    )

    response = client.post(
        f"/applications/{application_id}/interviews",
        headers=interviewer_headers,
        json={
            "scheduled_at": (
                datetime.now(timezone.utc) + timedelta(days=2)
            ).isoformat(),
            "duration_minutes": 60,
            "interview_type": "TECHNICAL",
        },
    )

    assert response.status_code == 403

    list_response = client.get(
        f"/applications/{application_id}/interviews",
        headers=interviewer_headers,
    )

    assert list_response.status_code == 403


def test_interview_rejects_timezone_naive_datetime(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "timezone_recruiter@example.com",
        "RECRUITER",
    )

    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        headers,
    )

    response = client.post(
        f"/applications/{application_id}/interviews",
        headers=headers,
        json={
            "scheduled_at": "2026-12-15T11:00:00",
            "duration_minutes": 60,
            "interview_type": "TECHNICAL",
        },
    )

    assert response.status_code in (400, 422)
