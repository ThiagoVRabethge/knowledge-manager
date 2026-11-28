import logging

import requests
from fastapi import HTTPException
from sqlmodel import Session

from app.use_cases.github_sync import GithubSyncUseCase

logger = logging.getLogger(__name__)


def sync_github_after_note_change_service(session: Session, user_id: str) -> None:
    try:
        GithubSyncUseCase(session).sync_user_data(user_id)
    except HTTPException as error:
        logger.warning(
            "GitHub sync failed after a note change for user %s: %s",
            user_id,
            error.detail,
        )
    except requests.RequestException:
        logger.exception(
            "GitHub request failed after a note change for user %s", user_id
        )
