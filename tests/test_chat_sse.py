"""
tests/test_chat_sse.py
======================
Lightweight SSE contract tests for the /api/chat endpoint.

Strategy
--------
- Pre-mock ``cortex.hybrid.router.ModelRouter`` in sys.modules *before* importing
  ``routers.chat``, so the module-level ``router_instance = ModelRouter()`` picks up
  our mock rather than spinning up real LLM adapters.
- Each test then configures ``chat_module.router_instance`` directly (or via
  ``patch.object``) so tests stay isolated from each other.

SSE contract validated:
  1. media_type == "text/event-stream"
  2. Body contains ``data:`` lines
  3. Start event    → ``{"type": "start", ...}``
  4. Token events   → ``{"type": "token", "content": <chunk>}``
  5. Done event     → ``{"type": "done", ...}``
  6. Empty message  → ``{"type": "error", ...}`` (no start / done)
  7. Router absent  → ``{"type": "error", ...}``
  8. Stream raises  → ``{"type": "error", ...}`` mid-stream
"""

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
_REPO_ROOT = Path(__file__).resolve().parent.parent
_API_DIR = _REPO_ROOT / "08-infrastructure" / "02-systems" / "ui-1" / "api"
_SYSTEMS_DIR = _REPO_ROOT / "08-infrastructure" / "02-systems"

for _p in (str(_API_DIR), str(_SYSTEMS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ---------------------------------------------------------------------------
# Pre-mock cortex BEFORE importing routers.chat
# chat.py runs ``router_instance = ModelRouter()`` at module level; we must
# intercept that call before the module is first loaded.
# ---------------------------------------------------------------------------
_mock_router_instance: MagicMock = MagicMock()
_mock_router_class: MagicMock = MagicMock(return_value=_mock_router_instance)

_mock_cortex_router_module = MagicMock()
_mock_cortex_router_module.ModelRouter = _mock_router_class

# Only inject mocks once (idempotent for repeated imports / re-runs)
sys.modules.setdefault("cortex", MagicMock())
sys.modules.setdefault("cortex.hybrid", MagicMock())
sys.modules["cortex.hybrid.router"] = _mock_cortex_router_module  # always override

# ---------------------------------------------------------------------------
# Import AFTER mocking — order matters
# ---------------------------------------------------------------------------
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from routers import chat as chat_module  # noqa: E402

# Build a minimal FastAPI app wired to the chat router
_app = FastAPI()
_app.include_router(chat_module.router)

client = TestClient(_app, raise_server_exceptions=False)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_sse_events(raw_body: str) -> list[dict]:
    """Parse ``data: <json>\\n\\n`` lines into a list of decoded dicts."""
    events = []
    for line in raw_body.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            payload = line[len("data:"):].strip()
            try:
                events.append(json.loads(payload))
            except json.JSONDecodeError:
                events.append({"_raw": payload})
    return events


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def reset_router_instance():
    """Restore the module-level router_instance after every test."""
    original = chat_module.router_instance
    yield
    chat_module.router_instance = original
    _mock_router_instance.reset_mock()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestSSEMediaType:
    """The endpoint must always return text/event-stream."""

    def test_media_type_is_event_stream(self):
        _mock_router_instance.route_stream.return_value = iter(["Hi"])
        resp = client.post("/api/chat", json={"message": "hello"})
        assert "text/event-stream" in resp.headers["content-type"]

    def test_status_code_is_200(self):
        _mock_router_instance.route_stream.return_value = iter(["Hi"])
        resp = client.post("/api/chat", json={"message": "hello"})
        assert resp.status_code == 200


class TestSSEEventSequence:
    """Happy-path: start → token(s) → done."""

    def test_start_event_emitted(self):
        _mock_router_instance.route_stream.return_value = iter(["Hello", " world"])
        resp = client.post("/api/chat", json={"message": "test"})
        events = _parse_sse_events(resp.text)
        types = [e.get("type") for e in events]
        assert "start" in types, f"Expected 'start' event, got: {types}"

    def test_token_events_emitted(self):
        _mock_router_instance.route_stream.return_value = iter(["Hello", " world"])
        resp = client.post("/api/chat", json={"message": "test"})
        events = _parse_sse_events(resp.text)
        token_events = [e for e in events if e.get("type") == "token"]
        assert len(token_events) == 2, f"Expected 2 token events, got: {token_events}"

    def test_token_content_matches_chunks(self):
        _mock_router_instance.route_stream.return_value = iter(["Hello", " world"])
        resp = client.post("/api/chat", json={"message": "test"})
        events = _parse_sse_events(resp.text)
        token_contents = [e["content"] for e in events if e.get("type") == "token"]
        assert token_contents == ["Hello", " world"]

    def test_done_event_emitted(self):
        _mock_router_instance.route_stream.return_value = iter(["Hello", " world"])
        resp = client.post("/api/chat", json={"message": "test"})
        events = _parse_sse_events(resp.text)
        types = [e.get("type") for e in events]
        assert "done" in types, f"Expected 'done' event, got: {types}"

    def test_event_order_start_tokens_done(self):
        _mock_router_instance.route_stream.return_value = iter(["Hello", " world"])
        resp = client.post("/api/chat", json={"message": "test"})
        events = _parse_sse_events(resp.text)
        types = [e.get("type") for e in events]
        assert types[0] == "start", f"First event should be 'start', got: {types}"
        assert types[-1] == "done", f"Last event should be 'done', got: {types}"
        assert all(t == "token" for t in types[1:-1]), f"Middle events should all be 'token': {types}"

    def test_data_lines_present_in_body(self):
        _mock_router_instance.route_stream.return_value = iter(["Hello", " world"])
        resp = client.post("/api/chat", json={"message": "test"})
        data_lines = [line for line in resp.text.splitlines() if line.strip().startswith("data:")]
        assert len(data_lines) > 0, "Response body should contain 'data:' lines"


class TestEmptyMessageError:
    """Empty / whitespace-only messages must return an error event immediately."""

    @pytest.mark.parametrize("bad_message", ["", "   ", "\t", "\n"])
    def test_empty_message_returns_error_event(self, bad_message):
        resp = client.post("/api/chat", json={"message": bad_message})
        assert resp.status_code == 200
        events = _parse_sse_events(resp.text)
        assert len(events) == 1, f"Expected exactly 1 error event, got: {events}"
        assert events[0].get("type") == "error"
        assert "Empty" in events[0].get("content", "")

    def test_empty_message_no_start_or_done(self):
        resp = client.post("/api/chat", json={"message": ""})
        events = _parse_sse_events(resp.text)
        types = [e.get("type") for e in events]
        assert "start" not in types
        assert "done" not in types


class TestRouterUnavailable:
    """When router_instance is None the endpoint emits an error event."""

    def test_none_router_returns_error_event(self):
        chat_module.router_instance = None
        resp = client.post("/api/chat", json={"message": "hello"})
        events = _parse_sse_events(resp.text)
        types = [e.get("type") for e in events]
        assert "error" in types

    def test_none_router_no_token_events(self):
        chat_module.router_instance = None
        resp = client.post("/api/chat", json={"message": "hello"})
        events = _parse_sse_events(resp.text)
        assert not any(e.get("type") == "token" for e in events)


class TestStreamException:
    """If route_stream() raises mid-stream, an error event is emitted."""

    def test_stream_exception_yields_error_event(self):
        _mock_router_instance.route_stream.side_effect = RuntimeError("LLM timeout")
        resp = client.post("/api/chat", json={"message": "test"})
        events = _parse_sse_events(resp.text)
        error_events = [e for e in events if e.get("type") == "error"]
        assert len(error_events) >= 1, f"Expected error event, got: {events}"
        assert "LLM timeout" in error_events[0].get("content", "")

    def test_stream_exception_still_has_start(self):
        """Start is emitted before route_stream is called; error follows."""
        _mock_router_instance.route_stream.side_effect = RuntimeError("oops")
        resp = client.post("/api/chat", json={"message": "test"})
        events = _parse_sse_events(resp.text)
        types = [e.get("type") for e in events]
        assert types[0] == "start"
        assert "error" in types


class TestSSEProtocolFormat:
    """Verify raw SSE wire format compliance."""

    def test_each_event_ends_with_double_newline(self):
        _mock_router_instance.route_stream.return_value = iter(["Hi"])
        resp = client.post("/api/chat", json={"message": "ping"})
        # Each SSE event block must be terminated by a blank line
        assert "\n\n" in resp.text, "SSE events should be separated by double newlines"

    def test_each_data_line_starts_with_data_colon(self):
        _mock_router_instance.route_stream.return_value = iter(["Hi"])
        resp = client.post("/api/chat", json={"message": "ping"})
        non_empty = [line for line in resp.text.splitlines() if line.strip()]
        for line in non_empty:
            assert line.startswith("data:"), f"Line does not start with 'data:': {line!r}"

    def test_event_payloads_are_valid_json(self):
        _mock_router_instance.route_stream.return_value = iter(["Hello", " world"])
        resp = client.post("/api/chat", json={"message": "test"})
        for line in resp.text.splitlines():
            if line.strip().startswith("data:"):
                raw = line.strip()[len("data:"):].strip()
                try:
                    json.loads(raw)
                except json.JSONDecodeError as exc:
                    pytest.fail(f"SSE payload is not valid JSON: {raw!r} — {exc}")
