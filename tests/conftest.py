from collections.abc import Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from scripts.seed import run_seed
from src.core.config import get_settings
from src.db.session import get_db
from src.main import app

settings = get_settings()

TABLES_TO_TRUNCATE = (
    "rating_history, ratings, user_movie_statuses, "
    "movie_actors, movie_directors, movie_genres, "
    "movies, persons, genres, users"
)


@pytest.fixture(scope="session")
def test_engine():
    """Apply Alembic migrations to the isolated test PostgreSQL database once per session."""
    project_root = Path(__file__).resolve().parent.parent
    alembic_cfg = Config(str(project_root / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(project_root / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", settings.test_database_url)
    command.upgrade(alembic_cfg, "head")

    engine = create_engine(settings.test_database_url, pool_pre_ping=True, future=True)
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def test_session_factory(test_engine):
    return sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
        class_=Session,
    )


@pytest.fixture()
def db_session(test_engine, test_session_factory) -> Generator[Session, None, None]:
    """Provide a clean test database session with all tables truncated before each test."""
    with test_engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE {TABLES_TO_TRUNCATE} RESTART IDENTITY CASCADE"))

    session = test_session_factory()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def seeded_db_session(db_session: Session) -> Session:
    """Populate the clean test database with the deterministic demo dataset."""
    run_seed(settings.test_database_url)
    db_session.expire_all()
    return db_session


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def seeded_client(seeded_db_session: Session) -> Generator[TestClient, None, None]:
    def _override_get_db() -> Generator[Session, None, None]:
        yield seeded_db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
