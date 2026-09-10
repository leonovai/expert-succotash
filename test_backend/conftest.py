import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path):
    from app.main import create_app

    app = create_app(db_path=tmp_path / "test.db")
    with TestClient(app) as c:
        yield c
