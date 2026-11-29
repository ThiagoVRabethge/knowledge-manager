import io

from fastapi.testclient import TestClient
from sqlmodel import Session

from src.domain.models import User
from src.infra.security import create_access_token
from tests.conftest import engine


def create_auth_headers(email: str) -> dict[str, str]:
    with Session(engine) as session:
        user = User(email=email, hashed_password="unused")
        session.add(user)
        session.commit()
        session.refresh(user)
        token = create_access_token({"sub": user.id})
    return {"Authorization": f"Bearer {token}"}


def test_upload_and_delete_image(client: TestClient):
    """Test uploading and deleting an image for a note."""
    auth_headers = create_auth_headers("test1@example.com")
    
    # Create a note first
    response = client.post(
        "/notes",
        json={"title": "Test Note", "content": "Test content"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    note = response.json()
    note_id = note["id"]

    # Upload an image
    files = {"file": ("test.png", io.BytesIO(b"fake image content"), "image/png")}
    response = client.post(
        f"/notes/{note_id}/images",
        files=files,
        headers=auth_headers,
    )
    assert response.status_code == 200
    image = response.json()
    assert image["original_filename"] == "test.png"
    assert image["content_type"] == "image/png"
    assert image["note_id"] == note_id
    image_id = image["id"]

    # Get the note and verify image is included
    response = client.get(
        f"/notes/{note_id}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    note = response.json()
    assert len(note["images"]) == 1
    assert note["images"][0]["id"] == image_id
    assert "data" not in note["images"][0]

    # Base64 data is fetched separately so note listings stay small.
    response = client.get(
        f"/notes/images/{image_id}/data",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["data"] == "ZmFrZSBpbWFnZSBjb250ZW50"

    # Serve the image
    response = client.get(
        f"/notes/images/{image_id}/file",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.content == b"fake image content"

    # Delete the image
    response = client.delete(
        f"/notes/images/{image_id}",
        headers=auth_headers,
    )
    assert response.status_code == 200

    # Verify image is removed
    response = client.get(
        f"/notes/{note_id}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    note = response.json()
    assert len(note["images"]) == 0

    # Try to serve deleted image - should 404
    response = client.get(
        f"/notes/images/{image_id}/file",
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_upload_invalid_image_type(client: TestClient):
    """Test uploading an invalid image type."""
    auth_headers = create_auth_headers("test2@example.com")
    
    # Create a note
    response = client.post(
        "/notes",
        json={"title": "Test Note", "content": "Test content"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    note_id = response.json()["id"]

    # Try to upload a text file
    files = {"file": ("test.txt", io.BytesIO(b"not an image"), "text/plain")}
    response = client.post(
        f"/notes/{note_id}/images",
        files=files,
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "Invalid image type" in response.json()["detail"]


def test_upload_large_image(client: TestClient):
    """Test uploading an image that's too large."""
    auth_headers = create_auth_headers("test3@example.com")
    
    # Create a note
    response = client.post(
        "/notes",
        json={"title": "Test Note", "content": "Test content"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    note_id = response.json()["id"]

    # Create a large file (11MB)
    large_content = b"x" * (11 * 1024 * 1024)
    files = {"file": ("large.png", io.BytesIO(large_content), "image/png")}
    response = client.post(
        f"/notes/{note_id}/images",
        files=files,
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "File too large" in response.json()["detail"]


def test_delete_other_users_image(client: TestClient):
    """Test that users cannot delete other users' images."""
    auth_headers_1 = create_auth_headers("test4a@example.com")
    auth_headers_2 = create_auth_headers("test4b@example.com")
    
    # Create a note as user 1
    response = client.post(
        "/notes",
        json={"title": "Test Note", "content": "Test content"},
        headers=auth_headers_1,
    )
    assert response.status_code == 200
    note_id = response.json()["id"]

    # Upload an image as user 1
    files = {"file": ("test.png", io.BytesIO(b"fake image"), "image/png")}
    response = client.post(
        f"/notes/{note_id}/images",
        files=files,
        headers=auth_headers_1,
    )
    assert response.status_code == 200
    image_id = response.json()["id"]

    # Try to delete as user 2 - should 404
    response = client.delete(
        f"/notes/images/{image_id}",
        headers=auth_headers_2,
    )
    assert response.status_code == 404

    # Image should still exist for user 1
    response = client.get(
        f"/notes/{note_id}",
        headers=auth_headers_1,
    )
    assert response.status_code == 200
    note = response.json()
    assert len(note["images"]) == 1


def test_delete_note_cleans_up_images(client: TestClient):
    """Test that deleting a note also deletes its images from database."""
    auth_headers = create_auth_headers("test5@example.com")
    
    # Create a note
    response = client.post(
        "/notes",
        json={"title": "Test Note With Image", "content": "Test content"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    note_id = response.json()["id"]

    # Upload an image
    files = {"file": ("cleanup.png", io.BytesIO(b"cleanup test"), "image/png")}
    response = client.post(
        f"/notes/{note_id}/images",
        files=files,
        headers=auth_headers,
    )
    assert response.status_code == 200
    image_data = response.json()
    image_id = image_data["id"]
    
    # Verify image data is stored (base64 encoded) through the data endpoint.
    response = client.get(
        f"/notes/images/{image_id}/data",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["data"] == "Y2xlYW51cCB0ZXN0"
    
    # Delete the note
    response = client.delete(
        f"/notes/{note_id}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    
    # Verify image cannot be served (deleted from database)
    response = client.get(
        f"/notes/images/{image_id}/file",
        headers=auth_headers,
    )
    assert response.status_code == 404