
import csv
import io

from app.models.user import User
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


def create_job(client, headers):
    response = client.post(
        "/jobs/",
        headers=headers,
        json={
            "title": "Software Engineer",
            "department": "Engineering",
            "description": "Bulk action test job",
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
            "notes": "Bulk action test",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_bulk_advance_applications(client, db_session):
    recruiter = create_user(
        db_session,
        "bulk_advance_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    first_id = create_application(
        client, headers, job_id,
        "Candidate One", "bulk_advance_one@example.com",
    )
    second_id = create_application(
        client, headers, job_id,
        "Candidate Two", "bulk_advance_two@example.com",
    )

    response = client.post(
        "/applications/bulk-action",
        headers=headers,
        json={
            "application_ids": [first_id, second_id],
            "action": "ADVANCE",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["succeeded"] == 2
    assert data["failed"] == 0

    assert all(item["success"] for item in data["results"])
    assert all(
        item["current_stage"] == "SCREENING"
        for item in data["results"]
    )


def test_bulk_reject_applications(client, db_session):
    recruiter = create_user(
        db_session,
        "bulk_reject_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    first_id = create_application(
        client, headers, job_id,
        "Candidate One", "bulk_reject_one@example.com",
    )
    second_id = create_application(
        client, headers, job_id,
        "Candidate Two", "bulk_reject_two@example.com",
    )

    response = client.post(
        "/applications/bulk-action",
        headers=headers,
        json={
            "application_ids": [first_id, second_id],
            "action": "REJECT",
            "reason": "Does not meet requirements",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["succeeded"] == 2
    assert data["failed"] == 0

    assert all(
        item["current_stage"] == "REJECTED"
        for item in data["results"]
    )


def test_bulk_action_supports_partial_success(client, db_session):
    recruiter = create_user(
        db_session,
        "bulk_partial_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    valid_id = create_application(
        client, headers, job_id,
        "Valid Candidate", "bulk_valid@example.com",
    )

    rejected_id = create_application(
        client, headers, job_id,
        "Rejected Candidate", "bulk_rejected@example.com",
    )

    reject_response = client.post(
        f"/applications/{rejected_id}/reject",
        headers=headers,
        json={"reason": "Not suitable"},
    )

    assert reject_response.status_code == 200

    response = client.post(
        "/applications/bulk-action",
        headers=headers,
        json={
            "application_ids": [valid_id, rejected_id],
            "action": "ADVANCE",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["succeeded"] == 1
    assert data["failed"] == 1

    results = {
        item["application_id"]: item
        for item in data["results"]
    }

    assert results[valid_id]["success"] is True
    assert results[valid_id]["current_stage"] == "SCREENING"

    assert results[rejected_id]["success"] is False
    assert results[rejected_id]["current_stage"] == "REJECTED"


def test_bulk_action_handles_nonexistent_application(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "bulk_missing_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    valid_id = create_application(
        client, headers, job_id,
        "Existing Candidate", "bulk_existing@example.com",
    )

    response = client.post(
        "/applications/bulk-action",
        headers=headers,
        json={
            "application_ids": [valid_id, 99999],
            "action": "ADVANCE",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["succeeded"] == 1
    assert data["failed"] == 1

    missing_result = next(
        item for item in data["results"]
        if item["application_id"] == 99999
    )

    assert missing_result["success"] is False
    assert missing_result["message"] == "Application not found"


def test_bulk_action_rejects_interviewer(client, db_session):
    recruiter = create_user(
        db_session,
        "bulk_permission_recruiter@example.com",
        "RECRUITER",
    )
    interviewer = create_user(
        db_session,
        "bulk_permission_interviewer@example.com",
        "INTERVIEWER",
    )

    recruiter_headers = get_auth_headers(recruiter)
    interviewer_headers = get_auth_headers(interviewer)

    job_id = create_job(client, recruiter_headers)

    application_id = create_application(
        client,
        recruiter_headers,
        job_id,
        "Permission Candidate",
        "bulk_permission_candidate@example.com",
    )

    response = client.post(
        "/applications/bulk-action",
        headers=interviewer_headers,
        json={
            "application_ids": [application_id],
            "action": "ADVANCE",
        },
    )

    assert response.status_code == 403


def test_bulk_action_rejects_duplicate_ids(client, db_session):
    recruiter = create_user(
        db_session,
        "bulk_duplicate_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)

    response = client.post(
        "/applications/bulk-action",
        headers=headers,
        json={
            "application_ids": [1, 1],
            "action": "ADVANCE",
        },
    )

    assert response.status_code == 422


def test_bulk_action_rejects_nonpositive_ids(client, db_session):
    recruiter = create_user(
        db_session,
        "bulk_invalid_id_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)

    response = client.post(
        "/applications/bulk-action",
        headers=headers,
        json={
            "application_ids": [0, -1],
            "action": "ADVANCE",
        },
    )

    assert response.status_code == 422


def test_bulk_action_rejects_empty_application_list(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "bulk_empty_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)

    response = client.post(
        "/applications/bulk-action",
        headers=headers,
        json={
            "application_ids": [],
            "action": "ADVANCE",
        },
    )

    assert response.status_code == 422


def test_csv_export_returns_correct_headers(client, db_session):
    recruiter = create_user(
        db_session,
        "csv_headers_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    create_application(
        client, headers, job_id,
        "CSV Candidate", "csv_candidate@example.com",
    )

    response = client.get(
        "/applications/export/csv",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert 'attachment; filename="open_applications.csv"' in (
        response.headers["content-disposition"]
    )

    rows = list(csv.reader(io.StringIO(response.text)))

    assert rows[0] == [
        "Application ID",
        "Candidate Name",
        "Candidate Email",
        "Job ID",
        "Job Title",
        "Source",
        "Current Stage",
        "Applied At",
        "Last Updated",
    ]


def test_csv_export_includes_active_applications(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "csv_active_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    application_id = create_application(
        client, headers, job_id,
        "Active CSV Candidate", "active_csv@example.com",
    )

    response = client.get(
        "/applications/export/csv",
        headers=headers,
    )

    assert response.status_code == 200

    rows = list(csv.reader(io.StringIO(response.text)))

    assert len(rows) == 2
    assert rows[1][0] == str(application_id)
    assert rows[1][1] == "Active CSV Candidate"
    assert rows[1][2] == "active_csv@example.com"
    assert rows[1][6] == "APPLIED"


def test_csv_export_excludes_rejected_and_hired_applications(
    client,
    db_session,
):
    recruiter = create_user(
        db_session,
        "csv_exclusion_recruiter@example.com",
        "RECRUITER",
    )
    headers = get_auth_headers(recruiter)
    job_id = create_job(client, headers)

    active_id = create_application(
        client, headers, job_id,
        "Active Candidate", "csv_active_exclusion@example.com",
    )

    rejected_id = create_application(
        client, headers, job_id,
        "Rejected Candidate", "csv_rejected@example.com",
    )

    hired_id = create_application(
        client, headers, job_id,
        "Hired Candidate", "csv_hired@example.com",
    )

    reject_response = client.post(
        f"/applications/{rejected_id}/reject",
        headers=headers,
        json={"reason": "Not suitable"},
    )
    assert reject_response.status_code == 200

    # Advance the hired candidate through the pipeline.
    for _ in range(4):
        advance_response = client.post(
            f"/applications/{hired_id}/advance",
            headers=headers,
        )
        assert advance_response.status_code == 200

    response = client.get(
        "/applications/export/csv",
        headers=headers,
    )

    assert response.status_code == 200

    rows = list(csv.reader(io.StringIO(response.text)))

    exported_ids = {
        int(row[0])
        for row in rows[1:]
    }

    assert active_id in exported_ids
    assert rejected_id not in exported_ids
    assert hired_id not in exported_ids


def test_csv_export_rejects_interviewer(client, db_session):
    recruiter = create_user(
        db_session,
        "csv_permission_recruiter@example.com",
        "RECRUITER",
    )
    interviewer = create_user(
        db_session,
        "csv_permission_interviewer@example.com",
        "INTERVIEWER",
    )

    interviewer_headers = get_auth_headers(interviewer)

    response = client.get(
        "/applications/export/csv",
        headers=interviewer_headers,
    )

    assert response.status_code == 403
