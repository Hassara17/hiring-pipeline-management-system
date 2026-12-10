
from app.models.user import User
from app.models.application import Application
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


def create_application(client, headers, email):
    job_response = client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": "Pipeline Test Engineer",
            "department": "Engineering",
            "description": "Job opening for pipeline testing",
            "status": "OPEN"
        }
    )
    assert job_response.status_code == 201

    job_id = job_response.json()["id"]

    response = client.post(
        "/applications/",
        headers=headers,
        json={
            "job_id": job_id,
            "candidate_name": "Pipeline Candidate",
            "candidate_email": email,
            "source": "LinkedIn",
            "notes": "Pipeline testing"
        }
    )
    assert response.status_code == 201

    return response.json()["id"]


def test_recruiter_can_advance_application(client, db_session):
    recruiter = create_user(
        db_session, "pipeline_advance@example.com", "RECRUITER"
    )
    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client, headers, "advance_candidate@example.com"
    )

    response = client.post(
        f"/applications/{application_id}/advance",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["current_stage"] == "SCREENING"


def test_recruiter_can_reject_application(client, db_session):
    recruiter = create_user(
        db_session, "pipeline_reject@example.com", "RECRUITER"
    )
    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client, headers, "reject_candidate@example.com"
    )

    response = client.post(
        f"/applications/{application_id}/reject",
        headers=headers,
        json={"reason": "Insufficient experience"}
    )

    assert response.status_code == 200
    assert response.json()["current_stage"] == "REJECTED"
    assert response.json()["rejected_from_stage"] == "APPLIED"


def test_recruiter_can_reinstate_application(client, db_session):
    recruiter = create_user(
        db_session, "pipeline_reinstate@example.com", "RECRUITER"
    )
    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client, headers, "reinstate_candidate@example.com"
    )

    advance_response = client.post(
        f"/applications/{application_id}/advance",
        headers=headers
    )
    assert advance_response.status_code == 200

    reject_response = client.post(
        f"/applications/{application_id}/reject",
        headers=headers,
        json={"reason": "Temporary rejection"}
    )
    assert reject_response.status_code == 200
    assert reject_response.json()["rejected_from_stage"] == "SCREENING"

    reinstate_response = client.post(
        f"/applications/{application_id}/reinstate",
        headers=headers
    )

    assert reinstate_response.status_code == 200
    assert reinstate_response.json()["current_stage"] == "SCREENING"
    assert reinstate_response.json()["rejected_from_stage"] is None


def test_rejected_application_cannot_be_advanced(client, db_session):
    recruiter = create_user(
        db_session, "pipeline_rejected_advance@example.com", "RECRUITER"
    )
    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client, headers, "rejected_advance@example.com"
    )

    client.post(
        f"/applications/{application_id}/reject",
        headers=headers,
        json={"reason": "Test rejection"}
    )

    response = client.post(
        f"/applications/{application_id}/advance",
        headers=headers
    )

    assert response.status_code == 400
    assert "reinstated" in response.json()["detail"]


def test_application_cannot_skip_pipeline_stage(client, db_session):
    recruiter = create_user(
        db_session, "pipeline_skip@example.com", "RECRUITER"
    )
    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client, headers, "skip_candidate@example.com"
    )

    response = client.post(
        f"/applications/{application_id}/move",
        headers=headers,
        json={"target_stage": "INTERVIEW"}
    )

    assert response.status_code == 400
    assert "Invalid stage transition" in response.json()["detail"]


def test_hired_application_cannot_be_advanced(client, db_session):
    recruiter = create_user(
        db_session, "pipeline_hired@example.com", "RECRUITER"
    )
    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client, headers, "hired_candidate@example.com"
    )

    # Move through the complete pipeline.
    for expected_stage in [
        "SCREENING", "INTERVIEW", "OFFER", "HIRED"
    ]:
        response = client.post(
            f"/applications/{application_id}/advance",
            headers=headers
        )
        assert response.status_code == 200
        assert response.json()["current_stage"] == expected_stage

    # HIRED is the final stage.
    final_response = client.post(
        f"/applications/{application_id}/advance",
        headers=headers
    )

    assert final_response.status_code == 400
    assert "final stage" in final_response.json()["detail"]


def test_pipeline_changes_are_recorded_in_history(client, db_session):
    recruiter = create_user(
        db_session, "pipeline_history@example.com", "RECRUITER"
    )
    headers = get_auth_headers(recruiter)

    application_id = create_application(
        client, headers, "history_candidate@example.com"
    )

    client.post(
        f"/applications/{application_id}/advance",
        headers=headers
    )

    client.post(
        f"/applications/{application_id}/reject",
        headers=headers,
        json={"reason": "History test"}
    )

    client.post(
        f"/applications/{application_id}/reinstate",
        headers=headers
    )

    history = (
        db_session.query(ApplicationHistory)
        .filter(ApplicationHistory.application_id == application_id)
        .order_by(ApplicationHistory.id)
        .all()
    )

    event_types = [record.event_type for record in history]

    assert event_types == [
        "APPLICATION_CREATED",
        "STAGE_CHANGED",
        "APPLICATION_REJECTED",
        "APPLICATION_REINSTATED"
    ]

    assert history[1].old_stage == "APPLIED"
    assert history[1].new_stage == "SCREENING"

    assert history[2].old_stage == "SCREENING"
    assert history[2].new_stage == "REJECTED"

    assert history[3].old_stage == "REJECTED"
    assert history[3].new_stage == "SCREENING"
