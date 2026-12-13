import os
import tempfile
from pathlib import Path

import pytest

_resolved_url = (
    os.environ.get("TEST_DATABASE_URL")
    or os.environ.get("DATABASE_URL")
    or os.environ.get("KOSMO_POSTGRES_DEV_URL")
)
if not _resolved_url:
    _tmp_dir = Path(tempfile.mkdtemp(prefix="kosmo_test_"))
    _resolved_url = f"sqlite:///{_tmp_dir / 'test.db'}"
os.environ["DATABASE_URL"] = _resolved_url
os.environ.setdefault("TESTING", "1")

from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.database import Base, engine
from backend.main import app


@pytest.fixture(scope="session", autouse=True)
def _prepare_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def _clean_database():
    yield
    with engine.begin() as connection:
        if engine.dialect.name == "sqlite":
            for table in reversed(Base.metadata.sorted_tables):
                connection.execute(table.delete())
        else:
            for table in reversed(Base.metadata.sorted_tables):
                connection.execute(
                    text(f'TRUNCATE TABLE "{table.name}" RESTART IDENTITY CASCADE')
                )


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
