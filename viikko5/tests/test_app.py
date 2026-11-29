import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
from unittest.mock import MagicMock, patch
import importlib.util
from pathlib import Path

_app_path = Path(__file__).resolve().parents[1] / "app.py"
_spec = importlib.util.spec_from_file_location("app", _app_path)
week5_app = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(week5_app)

def test_health_returns_sha(monkeypatch):
    monkeypatch.setattr(week5_app, "APP_SHA", "abc1234")
    client = week5_app.app.test_client()
    res = client.get("/viikko5/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok", "commit": "abc1234"}


def test_chat_mocks_ollama_and_db(monkeypatch):
    monkeypatch.setattr(week5_app, "ask_ollama", lambda prompt: "Mocked reply")

    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = []
    mock_conn = MagicMock()
    mock_conn.__enter__.return_value = mock_conn
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

    with patch.object(week5_app, "get_db_connection", return_value=mock_conn):
        client = week5_app.app.test_client()
        page = client.get("/viikko5/")
        assert page.status_code == 200

        res = client.post("/viikko5/api/chat", json={"message": "Hello"})
        assert res.status_code == 200
        assert res.get_json()["reply"] == "Mocked reply"
        assert mock_cursor.execute.call_count == 3
