from fastapi import BackgroundTasks

from src.domain.models import User
from src.routes.shared.schedule_github_sync_route import (
    schedule_github_sync_route,
)
from src.services.shared.sync_after_change_service import sync_after_change_service


def test_schedule_github_sync_skips_users_without_token():
    background_tasks = BackgroundTasks()
    user = User(email="user@example.com", hashed_password="unused")

    schedule_github_sync_route(background_tasks, user)

    assert background_tasks.tasks == []


def test_schedule_github_sync_uses_user_id_for_background_task():
    background_tasks = BackgroundTasks()
    user = User(
        email="user@example.com",
        hashed_password="unused",
        github_access_token="token",
    )

    schedule_github_sync_route(background_tasks, user)

    assert len(background_tasks.tasks) == 1
    task = background_tasks.tasks[0]
    assert task.func is sync_after_change_service
    assert task.args == (user.id,)
