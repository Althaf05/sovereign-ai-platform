import json

import pytest
from fastapi.testclient import TestClient

from sovereign_ai.api.main import create_app
from sovereign_ai.gateway.routes import get_provider
from sovereign_ai.policies.fakes import StaticPolicyClient
from sovereign_ai.routing.providers import MockLLM, MockMode
from sovereign_ai.tenants.store import InMemoryTenantStore

BODY = {"model": "mock-small", "messages": [{"role": "user", "content": "Hello there"}]}


@pytest.fixture
def ctx():
    store = InMemoryTenantStore()
    _, key = store.add_tenant("acme", {"mock-small"})
    app = create_app(tenant_store=store, policy_client=StaticPolicyClient())
    client = TestClient(app, headers={"Authorization": f"Bearer {key}"})
    return app, client


def test_non_streaming_response_shape(ctx):
    _, client = ctx
    response = client.post("/v1/chat/completions", json=BODY)
    assert response.status_code == 200
    data = response.json()
    assert data["object"] == "chat.completion"
    assert data["choices"][0]["message"]["content"].startswith("Mock answer")
    usage = data["usage"]
    assert usage["total_tokens"] == usage["prompt_tokens"] + usage["completion_tokens"]


def test_extra_openai_fields_are_ignored(ctx):
    _, client = ctx
    response = client.post("/v1/chat/completions", json={**BODY, "temperature": 0.2, "user": "x"})
    assert response.status_code == 200


def test_streaming_matches_non_streaming(ctx):
    _, client = ctx
    full = client.post("/v1/chat/completions", json=BODY).json()
    response = client.post("/v1/chat/completions", json={**BODY, "stream": True})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    lines = [line for line in response.text.splitlines() if line.startswith("data: ")]
    assert lines[-1] == "data: [DONE]"
    chunks = [json.loads(line[6:]) for line in lines[:-1]]
    text = "".join(c["choices"][0]["delta"].get("content", "") for c in chunks)
    assert text == full["choices"][0]["message"]["content"]
    assert chunks[-1]["choices"][0]["finish_reason"] == "stop"


def test_empty_messages_return_422(ctx):
    _, client = ctx
    response = client.post("/v1/chat/completions", json={"model": "mock-small", "messages": []})
    assert response.status_code == 422


def test_rate_limit_maps_to_429(ctx):
    app, client = ctx
    app.dependency_overrides[get_provider] = lambda: MockLLM(MockMode.RATE_LIMITED)
    response = client.post("/v1/chat/completions", json=BODY)
    assert response.status_code == 429
    assert response.json()["error"]["type"] == "rate_limit_error"


def test_unavailable_maps_to_503_even_when_streaming(ctx):
    app, client = ctx
    app.dependency_overrides[get_provider] = lambda: MockLLM(MockMode.UNAVAILABLE)
    response = client.post("/v1/chat/completions", json={**BODY, "stream": True})
    assert response.status_code == 503
    assert response.json()["error"]["type"] == "provider_unavailable"
