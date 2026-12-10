
from datetime import datetime, timedelta, timezone

from app.models.user import User
from app.models.application import Application
from app.core.security import hash_password, create_access_token


def create_user(db_session, email, role="RECRUITER"):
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
            "description": "Candidate search test job",
            "status": "OPEN",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def create_application(
    client,
    headers,
    job_id,
    name,
    email,
    source="LinkedIn",
):
    response = client.post(
        "/applications/",
        headers=headers,
        json={
            "job_id": job_id,
            "candidate_name": name,
            "candidate_email": email,
            "source": source,
            "notes": "Search test",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_search_applications_by_candidate_name(client, db_session):
    recruiter = create_user(
        db_session,
        "search_name_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    create_application(
        client, headers, job_id,
        "Rahul Sharma", "rahul_search@example.com",
    )
    create_application(
        client, headers, job_id,
        "Priya Verma", "priya_search@example.com",
    )

    response = client.get(
        "/applications/?search=rahul",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["results"][0]["candidate_name"] == "Rahul Sharma"


def test_search_applications_by_candidate_email(client, db_session):
    recruiter = create_user(
        db_session,
        "search_email_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    create_application(
        client, headers, job_id,
        "Candidate One", "one@example.com",
    )
    create_application(
        client, headers, job_id,
        "Candidate Two", "two@example.com",
    )

    response = client.get(
        "/applications/?search=two@example.com",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["results"][0]["candidate_email"] == "two@example.com"


def test_filter_applications_by_job(client, db_session):
    recruiter = create_user(
        db_session,
        "filter_job_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)

    job_one = create_job(client, headers, "Software Engineer")
    job_two = create_job(client, headers, "Data Analyst")

    create_application(
        client, headers, job_one,
        "Candidate One", "job_one@example.com",
    )
    create_application(
        client, headers, job_two,
        "Candidate Two", "job_two@example.com",
    )

    response = client.get(
        f"/applications/?job_id={job_two}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["results"][0]["job_id"] == job_two


def test_filter_applications_by_stage(client, db_session):
    recruiter = create_user(
        db_session,
        "filter_stage_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    application_one = create_application(
        client, headers, job_id,
        "Candidate One", "stage_one@example.com",
    )
    create_application(
        client, headers, job_id,
        "Candidate Two", "stage_two@example.com",
    )

    advance_response = client.post(
        f"/applications/{application_one}/advance",
        headers=headers,
    )

    assert advance_response.status_code == 200

    response = client.get(
        "/applications/?stage=SCREENING",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["results"][0]["current_stage"] == "SCREENING"


def test_filter_applications_by_source(client, db_session):
    recruiter = create_user(
        db_session,
        "filter_source_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    create_application(
        client, headers, job_id,
        "Candidate One", "source_one@example.com",
        source="LinkedIn",
    )
    create_application(
        client, headers, job_id,
        "Candidate Two", "source_two@example.com",
        source="Company Website",
    )

    response = client.get(
        "/applications/?source=linkedin",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["results"][0]["source"] == "LinkedIn"


def test_sort_applications_by_stage(client, db_session):
    recruiter = create_user(
        db_session,
        "sort_stage_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    application_one = create_application(
        client, headers, job_id,
        "Candidate One", "sort_one@example.com",
    )
    application_two = create_application(
        client, headers, job_id,
        "Candidate Two", "sort_two@example.com",
    )
    application_three = create_application(
        client, headers, job_id,
        "Candidate Three", "sort_three@example.com",
    )

    # Move the applications to different stages.
    response = client.post(
        f"/applications/{application_one}/advance",
        headers=headers,
    )
    assert response.status_code == 200

    for _ in range(2):
        response = client.post(
            f"/applications/{application_two}/advance",
            headers=headers,
        )
        assert response.status_code == 200

    response = client.get(
        "/applications/?sort_by=stage&sort_order=asc",
        headers=headers,
    )

    assert response.status_code == 200

    stages = [
        item["current_stage"]
        for item in response.json()["results"]
    ]

    assert stages == ["APPLIED", "SCREENING", "INTERVIEW"]


def test_sort_applications_by_applied_at(client, db_session):
    recruiter = create_user(
        db_session,
        "sort_date_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    first_id = create_application(
        client, headers, job_id,
        "Candidate One", "date_one@example.com",
    )
    second_id = create_application(
        client, headers, job_id,
        "Candidate Two", "date_two@example.com",
    )

    first = db_session.get(Application, first_id)
    second = db_session.get(Application, second_id)

    now = datetime.now(timezone.utc)

    first.applied_at = now - timedelta(days=2)
    second.applied_at = now - timedelta(days=1)

    db_session.commit()

    response = client.get(
        "/applications/?sort_by=applied_at&sort_order=asc",
        headers=headers,
    )

    assert response.status_code == 200

    ids = [
        item["id"]
        for item in response.json()["results"]
    ]

    assert ids == [first_id, second_id]


def test_sort_applications_by_updated_at(client, db_session):
    recruiter = create_user(
        db_session,
        "sort_updated_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    first_id = create_application(
        client, headers, job_id,
        "Candidate One", "updated_one@example.com",
    )
    second_id = create_application(
        client, headers, job_id,
        "Candidate Two", "updated_two@example.com",
    )

    first = db_session.get(Application, first_id)
    second = db_session.get(Application, second_id)

    now = datetime.now(timezone.utc)

    first.updated_at = now - timedelta(days=2)
    second.updated_at = now - timedelta(days=1)

    db_session.commit()

    response = client.get(
        "/applications/?sort_by=updated_at&sort_order=asc",
        headers=headers,
    )

    assert response.status_code == 200

    ids = [
        item["id"]
        for item in response.json()["results"]
    ]

    assert ids == [first_id, second_id]


def test_pagination_returns_correct_page(client, db_session):
    recruiter = create_user(
        db_session,
        "pagination_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    for index in range(5):
        create_application(
            client,
            headers,
            job_id,
            f"Candidate {index}",
            f"pagination_{index}@example.com",
        )

    first_response = client.get(
        "/applications/?page=1&page_size=2",
        headers=headers,
    )

    second_response = client.get(
        "/applications/?page=2&page_size=2",
        headers=headers,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first_data = first_response.json()
    second_data = second_response.json()

    assert first_data["total"] == 5
    assert first_data["total_pages"] == 3
    assert len(first_data["results"]) == 2

    assert second_data["page"] == 2
    assert len(second_data["results"]) == 2

    first_ids = {
        item["id"] for item in first_data["results"]
    }
    second_ids = {
        item["id"] for item in second_data["results"]
    }

    assert first_ids.isdisjoint(second_ids)


def test_invalid_pagination_parameters_are_rejected(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "invalid_pagination_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)

    invalid_urls = [
        "/applications/?page=0",
        "/applications/?page_size=0",
        "/applications/?page_size=101",
    ]

    for url in invalid_urls:
        response = client.get(url, headers=headers)
        assert response.status_code == 422


def test_invalid_stage_filter_is_rejected(client, db_session):
    recruiter = create_user(
        db_session,
        "invalid_stage_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)

    response = client.get(
        "/applications/?stage=INVALID_STAGE",
        headers=headers,
    )

    assert response.status_code == 422


def test_invalid_sort_parameters_are_rejected(client, db_session):
    recruiter = create_user(
        db_session,
        "invalid_sort_recruiter@example.com",
    )
    headers = get_auth_headers(recruiter)

    invalid_urls = [
        "/applications/?sort_by=candidate_name",
        "/applications/?sort_order=random",
    ]

    for url in invalid_urls:
        response = client.get(url, headers=headers)
        assert response.status_code == 422
