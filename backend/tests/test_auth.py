
def test_register_interviewer(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Interviewer",
            "email": "test_interviewer@example.com",
            "password": "TestPass@123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["full_name"] == "Test Interviewer"
    assert data["email"] == "test_interviewer@example.com"
    assert data["role"] == "INTERVIEWER"
    assert data["is_active"] is True


def test_duplicate_email_registration(client):
    payload = {
        "full_name": "Test Interviewer",
        "email": "duplicate@example.com",
        "password": "TestPass@123"
    }

    first_response = client.post(
        "/auth/register",
        json=payload
    )

    second_response = client.post(
        "/auth/register",
        json=payload
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Email is already registered"


def test_register_with_invalid_role(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Recruiter",
            "email": "invalid_role@example.com",
            "password": "TestPass@123",
            "role": "RECRUITER"
        }
    )

    assert response.status_code == 422


def test_successful_login_and_profile(client):
    # First register an interviewer.
    client.post(
        "/auth/register",
        json={
            "full_name": "Login Tester",
            "email": "login@example.com",
            "password": "TestPass@123"
        }
    )

    # Login.
    login_response = client.post(
        "/auth/login",
        json={
            "email": "login@example.com",
            "password": "TestPass@123"
        }
    )

    assert login_response.status_code == 200

    token_data = login_response.json()

    assert token_data["token_type"] == "bearer"
    assert token_data["access_token"]

    # Access profile using the returned token.
    headers = {
        "Authorization": f"Bearer {token_data['access_token']}"
    }

    profile_response = client.get(
        "/auth/me",
        headers=headers
    )

    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == "login@example.com"
    assert profile_response.json()["role"] == "INTERVIEWER"


def test_login_with_invalid_password(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Password Tester",
            "email": "password@example.com",
            "password": "CorrectPass@123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "password@example.com",
            "password": "WrongPass@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_profile_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
