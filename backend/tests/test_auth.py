from sqlmodel import select

from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import decrypt_secret, encrypt_secret, verify_password
from src.main import app


def test_github_login_returns_bearer_token_without_cookie(client, monkeypatch):
    monkeypatch.setattr(
        "src.services.auth.github_login_service.exchange_github_code_service",
        lambda code: "github-token",
    )
    monkeypatch.setattr(
        "src.services.auth.github_login_service.get_github_user_email_service",
        lambda access_token: {"email": "octocat@example.com"},
    )

    state = client.post(
        "/auth/oauth/state",
        json={"purpose": "login"},
    ).json()["state"]
    response = client.post(
        "/auth/github",
        json={"code": "oauth-code", "state": state},
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"
    assert "set-cookie" not in response.headers
    assert response.headers["cache-control"] == "no-store"
    session_generator = app.dependency_overrides[get_session]()
    session = next(session_generator)
    user = session.exec(select(User)).one()
    assert user.email == "octocat@example.com"
    assert user.github_access_token.startswith("enc:v1:")
    assert user.github_access_token != "github-token"
    session_generator.close()


def test_github_login_updates_existing_github_token(client, monkeypatch):
    monkeypatch.setattr(
        "src.services.auth.github_login_service.exchange_github_code_service",
        lambda code: "new-token",
    )
    monkeypatch.setattr(
        "src.services.auth.github_login_service.get_github_user_email_service",
        lambda access_token: {"email": "octocat@example.com"},
    )

    first_state = client.post(
        "/auth/oauth/state",
        json={"purpose": "login"},
    ).json()["state"]
    second_state = client.post(
        "/auth/oauth/state",
        json={"purpose": "login"},
    ).json()["state"]
    first = client.post(
        "/auth/github",
        json={"code": "first", "state": first_state},
    )
    second = client.post(
        "/auth/github",
        json={"code": "second", "state": second_state},
    )

    assert first.status_code == second.status_code == 200
    session_generator = app.dependency_overrides[get_session]()
    session = next(session_generator)
    users = session.exec(select(User)).all()
    assert len(users) == 1
    assert users[0].github_access_token.startswith("enc:v1:")
    assert users[0].github_access_token != "new-token"
    session_generator.close()


def test_password_registration_and_login_are_not_product_endpoints(client):
    assert client.post("/auth/register", json={}).status_code == 404
    assert client.post("/auth/login", data={}).status_code == 404


def test_me_authenticated(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_me_unauthenticated(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_cors_preflight_allows_bearer_without_credentials(client):
    response = client.options(
        "/auth/me",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "authorization" in response.headers["access-control-allow-headers"].lower()
    assert response.headers.get("access-control-allow-credentials") != "true"


def test_bearer_auth_ignores_cookie_and_rejects_disallowed_origin(client, monkeypatch):
    monkeypatch.setattr(
        "src.services.auth.github_login_service.exchange_github_code_service",
        lambda code: "github-token",
    )
    monkeypatch.setattr(
        "src.services.auth.github_login_service.get_github_user_email_service",
        lambda access_token: {"email": "cookie@example.com"},
    )

    state = client.post(
        "/auth/oauth/state",
        json={"purpose": "login"},
    ).json()["state"]
    login = client.post(
        "/auth/github",
        json={"code": "oauth-code", "state": state},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/auth/me", headers=auth_headers)
    assert me.status_code == 200
    assert me.json()["email"] == "cookie@example.com"

    cookie_auth = client.get(
        "/auth/me",
        headers={"Cookie": f"access_token={token}"},
    )
    assert cookie_auth.status_code == 401

    disallowed = client.post(
        "/auth/logout",
        headers={
            "Authorization": f"Bearer {token}",
            "Origin": "https://attacker.example",
        },
    )
    assert disallowed.status_code == 403

    logout = client.post(
        "/auth/logout",
        headers={
            "Authorization": f"Bearer {token}",
            "Origin": "http://localhost:5173",
        },
    )
    assert logout.status_code == 200
    assert "set-cookie" not in logout.headers


def test_verify_password_rejects_malformed_hash():
    assert verify_password("password", "not-an-argon2-hash") is False


def test_github_token_round_trip_is_encrypted():
    encrypted = encrypt_secret("github-secret")
    assert encrypted.startswith("enc:v1:")
    assert encrypted != "github-secret"
    assert decrypt_secret(encrypted) == "github-secret"


def test_github_login_rejects_invalid_oauth_state(client, monkeypatch):
    response = client.post(
        "/auth/github",
        json={"code": "oauth-code", "state": "invalid"},
    )
    assert response.status_code == 400
    assert "OAuth state" in response.json()["detail"]
