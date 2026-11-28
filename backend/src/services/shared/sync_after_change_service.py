import logging

import requests
from fastapi import HTTPException
from sqlmodel import Session

from src.infra.database import engine
from src.services.sync.sync_user_data_service import sync_user_data_service

logger = logging.getLogger(__name__)


def sync_after_change_service(user_id: str) -> None:
    with Session(engine) as session:
        try:
            sync_user_data_service(session, user_id)
        except HTTPException as error:
            logger.warning(
                "GitHub sync failed after a data change for user %s: %s",
                user_id,
                error.detail,
            )
        except requests.RequestException:
            logger.exception(
                "GitHub request failed after a data change for user %s", user_id
            )
