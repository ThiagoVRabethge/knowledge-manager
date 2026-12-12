import requests
from fastapi import HTTPException


def get_github_sync_status_service(access_token: str) -> dict:
    headers = {
        "Authorization": f"token {access_token}",
        "Accept": "application/vnd.github.v3+json",
    }
    user_response = requests.get(
        "https://api.github.com/user", headers=headers, timeout=30
    )
    if user_response.status_code != 200:
        raise HTTPException(status_code=400, detail="Invalid GitHub token")

    github_user = user_response.json()
    repo_name = "knowledge-backup"
    repo_url = f"https://api.github.com/repos/{github_user['login']}/{repo_name}"
    repo_check = requests.get(repo_url, headers=headers, timeout=30)
    if repo_check.status_code == 404:
        return {"synced": False, "repo_exists": False}

    contents_response = requests.get(
        f"{repo_url}/contents", headers=headers, timeout=30
    )
    files = []
    if contents_response.status_code == 200:
        files = [
            item["name"] for item in contents_response.json() if item["type"] == "file"
        ]
    return {
        "synced": True,
        "repo_exists": True,
        "repo_url": f"https://github.com/{github_user['login']}/{repo_name}",
        "files": files,
    }
