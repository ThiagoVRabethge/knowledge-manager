from fastapi import BackgroundTasks

from src.domain.models import User
from src.services.shared.sync_after_change_service import sync_after_change_service


def schedule_github_sync_route(
    background_tasks: BackgroundTasks,
    user: User,
) -> None:
    if user.github_access_token:
        background_tasks.add_task(sync_after_change_service, user.id)
