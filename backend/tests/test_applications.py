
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
            "description": "Test job opening for application tests",
            "status": "OPEN"
        }
    )

    assert response.status_code == 201

    return response.json()["id"]


def create_application(client, recruiter_headers, job_id, name, email):
    return client.post(
        "/applications/",
        headers=recruiter_headers,
        json={
            "job_id": job_id,
            "candidate_name": name,
            "candidate_email": email,
            "source": "LinkedIn",
            "notes": "Test application"
        }
    )


def test_recruiter_can_create_application(client, db_session):
    recruiter = create_user(
        db_session,
        "recruiter_app1@example.com",
        "RECRUITER"
    )

    headers = get_auth_headers(recruiter)
    job_id = create_open_job(client, headers)

    response = create_application(
        client,
        headers,
        job_id,
        "Rahul Sharma",
        "rahul_app1@example.com"
    )

    assert response.status_code == 201

    data = response.json()

    assert data["job_id"] == job_id
    assert data["candidate_name"] == "Rahul Sharma"
    assert data["candidate_email"] == "rahul_app1@example.com"
    assert data["current_stage"] == "APPLIED"
    assert data["source"] == "LinkedIn"


def test_application_creation_records_history(client, db_session):
    recruiter = create_user(
        db_session,
        "recruiter_history@example.com",
        "RECRUITER"
    )

    headers = get_auth_headers(recruiter)
    job_id = create_open_job(client, headers)

    response = create_application(
        client,
        headers,
        job_id,
        "Priya Verma",
        "priya_history@example.com"
    )

    assert response.status_code == 201

    application_id = response.json()["id"]

    history = db_session.query(ApplicationHistory).filter(
        ApplicationHistory.application_id == application_id
    ).first()

    assert history is not None
    assert history.actor_id == recruiter.id
    assert history.event_type == "APPLICATION_CREATED"
    assert history.new_stage == "APPLIED"


def test_interviewer_cannot_create_application(client, db_session):
    recruiter = create_user(
        db_session,
        "recruiter_app2@example.com",
        "RECRUITER"
    )

    interviewer = create_user(
        db_session,
        "interviewer_app2@example.com",
        "INTERVIEWER"
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    job_id = create_open_job(client, recruiter_headers)

    response = create_application(
        client,
        interviewer_headers,
        job_id,
        "Amit Kumar",
        "amit_app2@example.com"
    )

    assert response.status_code == 403


def test_application_rejects_invalid_job_id(client, db_session):
    recruiter = create_user(
        db_session,
        "recruiter_invalid_job@example.com",
        "RECRUITER"
    )

    headers = get_auth_headers(recruiter)

    response = create_application(
        client,
        headers,
        99999,
        "Invalid Candidate",
        "invalid_candidate@example.com"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Job opening not found"


def test_application_rejects_closed_or_archived_job(client, db_session):
    recruiter = create_user(
        db_session,
        "recruiter_closed_job@example.com",
        "RECRUITER"
    )

    headers = get_auth_headers(recruiter)

    # Create and close a job
    closed_job_id = create_open_job(client, headers)

    close_response = client.patch(
        f"/jobs/{closed_job_id}",
        headers=headers,
        json={"status": "CLOSED"}
    )

    assert close_response.status_code == 200

    closed_response = create_application(
        client,
        headers,
        closed_job_id,
        "Closed Job Candidate",
        "closed_candidate@example.com"
    )

    assert closed_response.status_code == 400

    # Create and archive another job
    archived_job_id = create_open_job(client, headers)

    archive_response = client.patch(
        f"/jobs/{archived_job_id}/archive",
        headers=headers
    )

    assert archive_response.status_code == 200

    archived_response = create_application(
        client,
        headers,
        archived_job_id,
        "Archived Job Candidate",
        "archived_candidate@example.com"
    )

    assert archived_response.status_code == 400


def test_recruiter_can_view_applications_with_pagination(client, db_session):
    recruiter = create_user(
        db_session,
        "recruiter_list@example.com",
        "RECRUITER"
    )

    headers = get_auth_headers(recruiter)
    job_id = create_open_job(client, headers)

    first = create_application(
        client,
        headers,
        job_id,
        "Candidate One",
        "candidate_one@example.com"
    )

    second = create_application(
        client,
        headers,
        job_id,
        "Candidate Two",
        "candidate_two@example.com"
    )

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get(
        "/applications/?page=1&page_size=1",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["page"] == 1
    assert data["page_size"] == 1
    assert data["total_pages"] == 2
    assert len(data["results"]) == 1


def test_recruiter_can_update_application_details(client, db_session):
    recruiter = create_user(
        db_session,
        "recruiter_update@example.com",
        "RECRUITER"
    )

    headers = get_auth_headers(recruiter)
    job_id = create_open_job(client, headers)

    create_response = create_application(
        client,
        headers,
        job_id,
        "Old Candidate",
        "old_candidate@example.com"
    )

    assert create_response.status_code == 201

    application_id = create_response.json()["id"]

    update_response = client.patch(
        f"/applications/{application_id}",
        headers=headers,
        json={
            "candidate_name": "Updated Candidate",
            "candidate_email": "updated_candidate@example.com",
            "source": "Company Website"
        }
    )

    assert update_response.status_code == 200

    data = update_response.json()

    assert data["candidate_name"] == "Updated Candidate"
    assert data["candidate_email"] == "updated_candidate@example.com"
    assert data["source"] == "Company Website"
    assert data["current_stage"] == "APPLIED"
