from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from src.infra.settings import settings

is_sqlite = settings.database_url.startswith("sqlite")


def database_url_for_driver(database_url: str) -> str:
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return database_url


engine = create_engine(
    database_url_for_driver(settings.database_url),
    echo=False,
    connect_args={"check_same_thread": False} if is_sqlite else {},
    pool_pre_ping=True,
)


def init_db() -> None:
    from src.domain import models  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
