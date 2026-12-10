
from app.models.user import User
from app.models.application_history import ApplicationHistory
from app.core.security import hash_password, create_access_token


def create_user(db_session, email, role):
    user = User(
        full_name=f"Test {role.title()}",
        email=email,
        password_hash=hash_password("TestPass@123"),
        role=role,
        is_active=True
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def get_auth_headers(user):
    token = create_access_token(user.id)
    return {"Authorization": f"Bearer {token}"}


def create_application(client, recruiter_headers, email):
    job_response = client.post(
        "/jobs/",
        headers=recruiter_headers,
        json={
            "title": "Interview Test Engineer",
            "department": "Engineering",
            "description": "Job opening for interview testing",
            "status": "OPEN"
        }
    )

    assert job_response.status_code == 201
    job_id = job_response.json()["id"]

    application_response = client.post(
        "/applications/",
        headers=recruiter_headers,
        json={
            "job_id": job_id,
            "candidate_name": "Interview Candidate",
            "candidate_email": email,
            "source": "LinkedIn",
            "notes": "Interview testing"
        }
    )

    assert application_response.status_code == 201

    return application_response.json()["id"]


def assign_interviewer(
    client,
    recruiter_headers,
    application_id,
    interviewer_id
):
    return client.post(
        f"/applications/{application_id}/interviewers",
        headers=recruiter_headers,
        json={"interviewer_ids": [interviewer_id]}
    )


def test_recruiter_can_assign_and_view_interviewer(
    client, db_session
):
    recruiter = create_user(
        db_session, "assign_recruiter@example.com", "RECRUITER"
    )
    interviewer = create_user(
        db_session, "assign_interviewer@example.com", "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        recruiter_headers,
        "assign_candidate@example.com"
    )

    assign_response = assign_interviewer(
        client,
        recruiter_headers,
        application_id,
        interviewer.id
    )

    assert assign_response.status_code == 201
    assert len(assign_response.json()) == 1
    assert assign_response.json()[0]["interviewer_id"] == interviewer.id

    view_response = client.get(
        f"/applications/{application_id}/interviewers",
        headers=recruiter_headers
    )

    assert view_response.status_code == 200
    assert len(view_response.json()) == 1
    assert view_response.json()[0]["interviewer_id"] == interviewer.id


def test_recruiter_can_remove_interviewer(client, db_session):
    recruiter = create_user(
        db_session, "remove_recruiter@example.com", "RECRUITER"
    )
    interviewer = create_user(
        db_session, "remove_interviewer@example.com", "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)

    application_id = create_application(
        client,
        recruiter_headers,
        "remove_candidate@example.com"
    )

    assign_response = assign_interviewer(
        client,
        recruiter_headers,
        application_id,
        interviewer.id
    )

    assert assign_response.status_code == 201

    remove_response = client.delete(
        f"/applications/{application_id}/interviewers/{interviewer.id}",
        headers=recruiter_headers
    )

    assert remove_response.status_code == 204

    view_response = client.get(
        f"/applications/{application_id}/interviewers",
        headers=recruiter_headers
    )

    assert view_response.status_code == 200
    assert view_response.json() == []


def test_interviewer_can_view_assigned_applications(
    client, db_session
):
    recruiter = create_user(
        db_session, "assigned_recruiter@example.com", "RECRUITER"
    )
    interviewer = create_user(
        db_session, "assigned_interviewer@example.com", "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    application_id = create_application(
        client,
        recruiter_headers,
        "assigned_candidate@example.com"
    )

    assign_response = assign_interviewer(
        client,
        recruiter_headers,
        application_id,
        interviewer.id
    )

    assert assign_response.status_code == 201

    response = client.get(
        "/interviews/assigned-applications",
        headers=interviewer_headers
    )

    assert response.status_code == 200

    application_ids = [
        item["id"] for item in response.json()
    ]

    assert application_id in application_ids


def test_assigned_interviewer_can_submit_feedback(
    client, db_session
):
    recruiter = create_user(
        db_session, "feedback_recruiter@example.com", "RECRUITER"
    )
    interviewer = create_user(
        db_session, "feedback_interviewer@example.com", "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    application_id = create_application(
        client,
        recruiter_headers,
        "feedback_candidate@example.com"
    )

    assign_response = assign_interviewer(
        client,
        recruiter_headers,
        application_id,
        interviewer.id
    )

    assert assign_response.status_code == 201

    response = client.post(
        f"/applications/{application_id}/feedback",
        headers=interviewer_headers,
        json={
            "rating": 4,
            "comments": "Strong technical knowledge and communication."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["application_id"] == application_id
    assert data["interviewer_id"] == interviewer.id
    assert data["rating"] == 4
    assert data["comments"] == (
        "Strong technical knowledge and communication."
    )

    history = db_session.query(ApplicationHistory).filter(
        ApplicationHistory.application_id == application_id,
        ApplicationHistory.event_type == "FEEDBACK_SUBMITTED"
    ).first()

    assert history is not None
    assert history.actor_id == interviewer.id


def test_unassigned_interviewer_cannot_submit_feedback(
    client, db_session
):
    recruiter = create_user(
        db_session, "unassigned_recruiter@example.com", "RECRUITER"
    )
    interviewer = create_user(
        db_session, "unassigned_interviewer@example.com", "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    application_id = create_application(
        client,
        recruiter_headers,
        "unassigned_candidate@example.com"
    )

    response = client.post(
        f"/applications/{application_id}/feedback",
        headers=interviewer_headers,
        json={
            "rating": 3,
            "comments": "Test feedback"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You are not assigned to this application"
    )


def test_interviewer_cannot_submit_duplicate_feedback(
    client, db_session
):
    recruiter = create_user(
        db_session, "duplicate_feedback_recruiter@example.com", "RECRUITER"
    )
    interviewer = create_user(
        db_session, "duplicate_feedback_interviewer@example.com",
        "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    application_id = create_application(
        client,
        recruiter_headers,
        "duplicate_feedback_candidate@example.com"
    )

    assign_response = assign_interviewer(
        client,
        recruiter_headers,
        application_id,
        interviewer.id
    )

    assert assign_response.status_code == 201

    payload = {
        "rating": 5,
        "comments": "Excellent candidate."
    }

    first_response = client.post(
        f"/applications/{application_id}/feedback",
        headers=interviewer_headers,
        json=payload
    )

    second_response = client.post(
        f"/applications/{application_id}/feedback",
        headers=interviewer_headers,
        json=payload
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_interviewer_cannot_assign_other_interviewers(
    client, db_session
):
    recruiter = create_user(
        db_session, "role_recruiter@example.com", "RECRUITER"
    )
    interviewer_one = create_user(
        db_session, "role_interviewer_one@example.com", "INTERVIEWER"
    )
    interviewer_two = create_user(
        db_session, "role_interviewer_two@example.com", "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer_one)

    application_id = create_application(
        client,
        recruiter_headers,
        "role_candidate@example.com"
    )

    response = assign_interviewer(
        client,
        interviewer_headers,
        application_id,
        interviewer_two.id
    )

    assert response.status_code == 403
