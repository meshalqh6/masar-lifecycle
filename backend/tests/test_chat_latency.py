import json
from contextlib import contextmanager

import pytest
from sqlalchemy import select

from app import agent, ollama, schemas
from app.database import models as m


def mock_model_stream(monkeypatch, chunks):
    class Response:
        def raise_for_status(self):
            pass

        def iter_lines(self):
            for chunk in chunks:
                yield json.dumps(chunk)

    @contextmanager
    def request(self, method, url, **kwargs):
        payload = kwargs["json"]
        assert payload["stream"] is True
        assert payload["think"] is False
        assert payload["keep_alive"] == "30m"
        assert payload["tools"] == [{"type": "function"}]
        yield Response()

    monkeypatch.setattr("httpx.Client.stream", request)


def test_ollama_stream_yields_before_model_finishes(monkeypatch):
    mock_model_stream(monkeypatch, [
        {"message": {"content": "Hello"}},
        {"message": {"tool_calls": [{"function": {"name": "example", "arguments": {}}}]}},
        {"done": True, "message": {"content": ""}},
    ])
    stream = ollama.stream_response([], tools=[{"type": "function"}])
    assert next(stream) == {"content": "Hello"}
    assert next(stream)["tool_calls"][0]["function"]["name"] == "example"
    list(stream)


@pytest.mark.parametrize("ending", [None, {"error": "inference failed"}, {"done": True, "done_reason": "length"}])
def test_ollama_rejects_incomplete_or_failed_stream(monkeypatch, ending):
    chunks = [{"message": {"content": "Partial"}}]
    if ending:
        chunks.append(ending)
    mock_model_stream(monkeypatch, chunks)
    with pytest.raises(ollama.ModelUnavailable):
        list(ollama.stream_response([], tools=[{"type": "function"}]))


def test_agent_first_token_precedes_completion_without_second_generation(db, actor, monkeypatch):
    conversation = m.AgentConversation(user_id=actor.id)
    db.add(conversation)
    db.commit()
    calls = []
    def stream_response(messages, tools=None):
        calls.append(messages)
        yield {"content": "Hello"}
        assert len(calls) == 1
        yield {"content": ", welcome!"}
    monkeypatch.setattr(ollama, "stream_response", stream_response)
    monkeypatch.setattr(ollama, "chat", lambda *a, **k: pytest.fail("Greeting must not generate a second answer"))
    data = schemas.ChatInput(conversation_id=conversation.id, message="hi", request_key="latency-first-token")
    events = agent.run_chat(data, actor.id)
    while True:
        item = next(events)
        if item.startswith("event: token"):
            break
    assert '"text": "Hello"' in item
    db.expire_all()
    assert db.scalar(select(m.AgentWorkflow)).state == "RUNNING"
    remaining = "".join(events)
    assert "event: done" in remaining
    db.expire_all()
    assert db.scalar(select(m.AgentMessage).where(m.AgentMessage.role == "assistant")).content == "Hello, welcome!"
    assert len(calls) == 1


def test_interrupted_tool_stream_never_executes_pending_tools(client, db, monkeypatch):
    def interrupted(*a, **k):
        yield {"tool_calls": [{"function": {"name": "calculate_saudization", "arguments": {}}}]}
        raise ollama.ModelUnavailable("Model stream interrupted")
    monkeypatch.setattr(ollama, "stream_response", interrupted)
    monkeypatch.setattr(agent, "execute", lambda *a, **k: pytest.fail("Incomplete stream must not execute tools"))
    conversation = client.post("/api/agent/conversations").json()
    response = client.post("/api/agent/chat", json={
        "conversation_id": conversation["id"], "message": "hi", "request_key": "latency-interrupted",
    })
    assert "event: error" in response.text
    assert "event: done" not in response.text
    assert db.scalar(select(m.AgentToolExecution)) is None
    assert db.scalar(select(m.AgentWorkflow)).state == "FAILED"
