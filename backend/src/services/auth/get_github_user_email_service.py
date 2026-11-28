import requests

GITHUB_API_URL = "https://api.github.com"


def get_github_user_email_service(access_token: str) -> dict:
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    user_response = requests.get(f"{GITHUB_API_URL}/user", headers=headers, timeout=30)
    user_response.raise_for_status()
    user_data = user_response.json()

    emails_response = requests.get(
        f"{GITHUB_API_URL}/user/emails", headers=headers, timeout=30
    )
    emails_response.raise_for_status()
    emails = emails_response.json()

    primary_email = next(
        (email.get("email") for email in emails if email.get("primary")),
        emails[0].get("email") if emails else None,
    )
    return {
        "id": str(user_data.get("id")),
        "login": user_data.get("login"),
        "email": primary_email or f"{user_data.get('login')}@github.com",
        "avatar_url": user_data.get("avatar_url"),
    }
