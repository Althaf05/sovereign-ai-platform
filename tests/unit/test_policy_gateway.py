from fastapi.testclient import TestClient

from sovereign_ai.api.main import create_app
from sovereign_ai.gateway.routes import get_provider
from sovereign_ai.policies.fakes import StaticPolicyClient
from sovereign_ai.routing.providers import MockLLM
from sovereign_ai.tenants.store import InMemoryTenantStore

BODY = {"model": "mock-small", "messages": [{"role": "user", "content": "Hello there"}]}


class CountingProvider(MockLLM):
    def __init__(self) -> None:
        super().__init__()
        self.calls = 0

    async def complete(self, request):
        self.calls += 1
        return await super().complete(request)


def build(policy: StaticPolicyClient):
    store = InMemoryTenantStore()
    _, key = store.add_tenant("acme", {"mock-small"})
    app = create_app(tenant_store=store, policy_client=policy)
    provider = CountingProvider()
    app.dependency_overrides[get_provider] = lambda: provider
    client = TestClient(app, headers={"Authorization": f"Bearer {key}"})
    return client, provider


def test_allowed_request_reaches_provider_and_input_has_no_prompt():
    policy = StaticPolicyClient(allowed=True)
    client, provider = build(policy)
    response = client.post("/v1/chat/completions", json=BODY)
    assert response.status_code == 200
    assert provider.calls == 1
    policy_input = policy.inputs[0]
    assert policy_input["tenant"]["id"].startswith("tnt_")
    assert policy_input["provider"]["type"] == "mock"
    assert "Hello there" not in str(policy_input)


def test_denied_request_returns_403_and_skips_provider():
    policy = StaticPolicyClient(allowed=False, reasons=("external_provider_not_permitted",))
    client, provider = build(policy)
    response = client.post("/v1/chat/completions", json=BODY)
    assert response.status_code == 403
    assert response.json()["error"]["type"] == "policy_denied"
    assert "external_provider_not_permitted" in response.json()["error"]["message"]
    assert provider.calls == 0


def test_policy_outage_fails_closed_and_skips_provider():
    client, provider = build(StaticPolicyClient(unavailable=True))
    response = client.post("/v1/chat/completions", json=BODY)
    assert response.status_code == 503
    assert response.json()["error"]["type"] == "policy_unavailable"
    assert provider.calls == 0


def test_streaming_request_is_also_denied():
    client, _ = build(StaticPolicyClient(allowed=False, reasons=("missing_tenant",)))
    response = client.post("/v1/chat/completions", json={**BODY, "stream": True})
    assert response.status_code == 403
