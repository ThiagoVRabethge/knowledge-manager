import base64

import requests
from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import Collection, Folder, Note
from src.repositories.collections.list_collection_items_repository import (
    list_collection_items_repository,
)
from src.repositories.collections.list_collections_by_user_repository import (
    list_collections_by_user_repository,
)
from src.repositories.folders.list_folders_by_user_repository import (
    list_folders_by_user_repository,
)
from src.repositories.notes.get_notes_by_user_repository import (
    get_notes_by_user_repository,
)
from src.repositories.users.get_user_by_id_repository import (
    get_user_by_id_repository,
)


def sync_to_github_service(session: Session, user_id: str, access_token: str) -> dict:
    user = get_user_by_id_repository(session, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    notes: list[Note] = get_notes_by_user_repository(session, user_id)
    folders: list[Folder] = list_folders_by_user_repository(session, user_id)
    collections: list[Collection] = list_collections_by_user_repository(
        session, user_id
    )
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
    repo_api_url = f"https://api.github.com/repos/{github_user['login']}/{repo_name}"
    repo_check = requests.get(repo_api_url, headers=headers, timeout=30)
    if repo_check.status_code == 404:
        create_repo = requests.post(
            "https://api.github.com/user/repos",
            headers=headers,
            json={"name": repo_name, "private": True, "auto_init": True},
            timeout=30,
        )
        if create_repo.status_code not in (201, 422):
            raise HTTPException(status_code=400, detail="Failed to create repository")

    folder_map = {folder.id: folder for folder in folders}
    folder_notes: dict[str, list[Note]] = {}
    for note in notes:
        folder_id = note.folder_id or "root"
        folder_notes.setdefault(folder_id, []).append(note)

    def get_folder_path(folder_id: str) -> str:
        if folder_id == "root":
            return ""
        folder = folder_map.get(folder_id)
        if folder is None:
            return ""
        parts = []
        current = folder
        while current:
            parts.append(current.name)
            current = folder_map.get(current.parent_id) if current.parent_id else None
        return "/".join(reversed(parts)) + "/" if parts else ""

    uploaded = 0
    errors = []
    for folder_id, note_list in folder_notes.items():
        folder_path = get_folder_path(folder_id)
        for note in note_list:
            safe_title = "".join(
                character
                for character in note.title
                if character.isalnum() or character in (" ", "-", "_")
            ).rstrip()
            file_path = f"{folder_path}{safe_title.replace(' ', '-')}.md"
            content_response = requests.get(
                f"{repo_api_url}/contents/{file_path}",
                headers=headers,
                timeout=30,
            )
            sha = (
                content_response.json().get("sha")
                if content_response.status_code == 200
                else None
            )
            payload = {
                "message": f"Update note: {note.title}",
                "content": base64.b64encode((note.content or "").encode()).decode(),
            }
            if sha:
                payload["sha"] = sha
            put_response = requests.put(
                f"{repo_api_url}/contents/{file_path}",
                headers=headers,
                json=payload,
                timeout=30,
            )
            if put_response.status_code in (200, 201):
                uploaded += 1
            else:
                errors.append(f"{file_path}: {put_response.status_code}")

    for collection in collections:
        items = list_collection_items_repository(session, collection.id)
        safe_name = "".join(
            character
            for character in collection.name
            if character.isalnum() or character in (" ", "-", "_")
        ).rstrip()
        file_path = f"collections/{safe_name.replace(' ', '-').lower()}.md"
        markdown = f"# {collection.name}\\n\\n"
        if items:
            markdown += "## Links\\n\\n"
            for item in items:
                markdown += f"- [{item.title}]({item.url})"
                if item.description:
                    markdown += f" — {item.description}"
                markdown += "\\n"
        else:
            markdown += "*Nenhum link nesta coleção.*\\n"

        content_response = requests.get(
            f"{repo_api_url}/contents/{file_path}",
            headers=headers,
            timeout=30,
        )
        sha = (
            content_response.json().get("sha")
            if content_response.status_code == 200
            else None
        )
        payload = {
            "message": f"Update collection: {collection.name}",
            "content": base64.b64encode(markdown.encode("utf-8")).decode("utf-8"),
        }
        if sha:
            payload["sha"] = sha
        put_response = requests.put(
            f"{repo_api_url}/contents/{file_path}",
            headers=headers,
            json=payload,
            timeout=30,
        )
        if put_response.status_code in (200, 201):
            uploaded += 1
        else:
            errors.append(f"{file_path}: {put_response.status_code}")

    return {
        "ok": True,
        "uploaded_files": uploaded,
        "errors": errors,
        "repo_url": f"https://github.com/{github_user['login']}/{repo_name}",
    }
