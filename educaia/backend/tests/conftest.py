import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import config  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "teste.db")
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as c:
        yield c


def entrar(client, nome=None):
    """nome=None -> conta de demonstração; caso contrário entra com esse nome."""
    r = client.post("/api/entrar", json={"demo": True} if nome is None else {"nome": nome})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}
