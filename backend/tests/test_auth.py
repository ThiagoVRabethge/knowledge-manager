from sqlmodel import select

from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import decrypt_secret, encrypt_secret, verify_password
from src.main import app


def test_github_login_creates_user_and_cookie(client, monkeypatch):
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
    assert response.json() == {"ok": True}
    assert "access_token" not in response.text
    assert response.headers["set-cookie"].startswith("access_token=")
    assert "HttpOnly" in response.headers["set-cookie"]
    assert "Max-Age=" in response.headers["set-cookie"]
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
        headers={"Origin": "http://localhost:5173"},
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


def test_auth_cookie_is_accepted_and_rejects_disallowed_origin(client, monkeypatch):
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
    set_cookie = login.headers["set-cookie"]
    assert "access_token=" in set_cookie
    cookie_value = set_cookie.split("access_token=", 1)[1].split(";", 1)[0]
    client.cookies.set("access_token", cookie_value)

    me = client.get("/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "cookie@example.com"

    missing_origin = client.post("/auth/logout")
    assert missing_origin.status_code == 403

    disallowed = client.post(
        "/auth/logout",
        headers={"Origin": "https://attacker.example"},
    )
    assert disallowed.status_code == 403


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
