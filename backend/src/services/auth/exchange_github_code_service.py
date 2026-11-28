import requests

from src.infra.settings import settings

GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"


def exchange_github_code_service(code: str) -> str:
    if not settings.github_client_id or not settings.github_client_secret:
        raise ValueError("GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET must be configured")

    response = requests.post(
        GITHUB_TOKEN_URL,
        headers={"Accept": "application/json"},
        data={
            "client_id": settings.github_client_id,
            "client_secret": settings.github_client_secret,
            "code": code,
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    if "error" in data:
        raise ValueError(
            f"GitHub OAuth error: {data.get('error_description', data['error'])}"
        )
    return data.get("access_token", "")
