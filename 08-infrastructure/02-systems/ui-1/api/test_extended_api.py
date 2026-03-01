import json
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

api_dir = Path(__file__).parent
sys.path.insert(0, str(api_dir))

from main import app  # noqa: E402

client = TestClient(app)


def test_knowledge_endpoint_no_query():
    response = client.get("/api/knowledge")
    assert response.status_code == 400
    assert response.json() == {"detail": "Query parameter is required"}


def test_knowledge_endpoint_with_query():

    response = client.get("/api/knowledge?query=test")
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert data["query"] == "test"
    assert "results" in data
    assert isinstance(data["results"], list)


@patch("routers.chat.router_instance")
def test_chat_endpoint_streaming(mock_router):
    """Test SSE streaming with mocked LLM response."""
    mock_router.route_stream.return_value = ["Mocked ", "LLM ", "response"]

    payload = {"message": "hello"}

    with client.stream("POST", "/api/chat", json=payload) as response:
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/event-stream; charset=utf-8"

        lines = []
        for line in response.iter_lines():
            if line:
                lines.append(line)

        assert len(lines) >= 5, f"Expected >= 5 SSE lines, got {len(lines)}"

        assert lines[0].startswith("data: "), "First line should be SSE data"
        data = json.loads(lines[0][6:])
        assert data["type"] == "start", "First event should be 'start'"

        tokens = []
        for line in lines[1:-1]:
            if line.startswith("data: "):
                event = json.loads(line[6:])
                if event["type"] == "token":
                    tokens.append(event["content"])

        assert tokens == ["Mocked ", "LLM ", "response"], f"Expected mocked chunks, got {tokens}"

        last_event = json.loads(lines[-1][6:])
        assert last_event["type"] == "done", "Last event should be 'done'"
