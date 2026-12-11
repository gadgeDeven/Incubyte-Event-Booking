
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import database as database_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        tmp_path / "test_events.db",
    )

    database_module.initialize_database()

    return TestClient(app)
