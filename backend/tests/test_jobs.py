
from app.models.user import User
from app.core.security import hash_password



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


def get_auth_headers(client, email):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPass@123"
        }
    )
    assert response.status_code == 200

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_recruiter_can_create_job(client, db_session):
    create_user(db_session, "recruiter_jobs@example.com", "RECRUITER")
    headers = get_auth_headers(client, "recruiter_jobs@example.com")

    response = client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": "AI Engineer",
            "department": "Artificial Intelligence",
            "description": "Develop and maintain AI and machine learning systems.",
            "status": "OPEN"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "AI Engineer"
    assert data["department"] == "Artificial Intelligence"
    assert data["status"] == "OPEN"
    assert data["is_archived"] is False


def test_interviewer_cannot_create_job(client, db_session):
    create_user(db_session, "interviewer_jobs@example.com", "INTERVIEWER")
    headers = get_auth_headers(client, "interviewer_jobs@example.com")

    response = client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": "Backend Developer",
            "department": "Engineering",
            "description": "Develop and maintain backend services."
        }
    )

    assert response.status_code == 403


def test_authenticated_user_can_view_jobs(client, db_session):
    create_user(db_session, "recruiter_view@example.com", "RECRUITER")
    headers = get_auth_headers(client, "recruiter_view@example.com")

    client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": "Data Scientist",
            "department": "Data Science",
            "description": "Build machine learning and data analytics solutions."
        }
    )

    response = client.get("/jobs/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Data Scientist"


def test_recruiter_can_update_job(client, db_session):
    create_user(db_session, "recruiter_update@example.com", "RECRUITER")
    headers = get_auth_headers(client, "recruiter_update@example.com")

    create_response = client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": "Junior Developer",
            "department": "Engineering",
            "description": "Work on software development projects."
        }
    )

    job_id = create_response.json()["id"]

    response = client.patch(
        f"/jobs/{job_id}",
        headers=headers,
        json={"title": "Senior Developer", "status": "CLOSED"}
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Senior Developer"
    assert response.json()["status"] == "CLOSED"


def test_recruiter_can_archive_and_restore_job(client, db_session):
    create_user(db_session, "recruiter_archive@example.com", "RECRUITER")
    headers = get_auth_headers(client, "recruiter_archive@example.com")

    create_response = client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": "ML Engineer",
            "department": "AI",
            "description": "Develop machine learning applications."
        }
    )

    job_id = create_response.json()["id"]

    archive_response = client.patch(
        f"/jobs/{job_id}/archive",
        headers=headers
    )

    assert archive_response.status_code == 200
    assert archive_response.json()["is_archived"] is True

    restore_response = client.patch(
        f"/jobs/{job_id}/restore",
        headers=headers
    )

    assert restore_response.status_code == 200
    assert restore_response.json()["is_archived"] is False


def test_interviewer_cannot_view_archived_jobs(client, db_session):
    create_user(db_session, "recruiter_create@example.com", "RECRUITER")
    create_user(db_session, "interviewer_archived@example.com", "INTERVIEWER")

    recruiter_headers = get_auth_headers(
        client, "recruiter_create@example.com"
    )
    interviewer_headers = get_auth_headers(
        client, "interviewer_archived@example.com"
    )

    create_response = client.post(
        "/jobs/",
        headers=recruiter_headers,
        json={
            "title": "Archived Job",
            "department": "Engineering",
            "description": "This job will be archived for testing."
        }
    )

    job_id = create_response.json()["id"]

    client.patch(
        f"/jobs/{job_id}/archive",
        headers=recruiter_headers
    )

    response = client.get(
        "/jobs/?include_archived=true",
        headers=interviewer_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Only recruiters can view archived jobs"
