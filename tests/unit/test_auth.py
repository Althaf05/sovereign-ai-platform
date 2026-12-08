import pytest
from fastapi.testclient import TestClient

from sovereign_ai.api.main import create_app
from sovereign_ai.identity.keys import hash_api_key
from sovereign_ai.policies.fakes import StaticPolicyClient
from sovereign_ai.tenants.store import InMemoryTenantStore

BODY = {"model": "mock-small", "messages": [{"role": "user", "content": "Hi"}]}


@pytest.fixture
def env():
    store = InMemoryTenantStore()
    tenant, key = store.add_tenant("acme", {"mock-small"})
    client = TestClient(create_app(tenant_store=store, policy_client=StaticPolicyClient()))
    return client, store, tenant, key


def bearer(key: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {key}"}


def test_missing_key_returns_401(env):
    client, *_ = env
    response = client.post("/v1/chat/completions", json=BODY)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json()["error"]["type"] == "invalid_api_key"


def test_wrong_key_returns_401(env):
    client, *_ = env
    response = client.post("/v1/chat/completions", json=BODY, headers=bearer("sk-sov-wrong"))
    assert response.status_code == 401


def test_valid_key_returns_200(env):
    client, _, _, key = env
    response = client.post("/v1/chat/completions", json=BODY, headers=bearer(key))
    assert response.status_code == 200


def test_suspended_tenant_returns_403(env):
    client, store, tenant, key = env
    store.suspend(tenant.id)
    response = client.post("/v1/chat/completions", json=BODY, headers=bearer(key))
    assert response.status_code == 403
    assert response.json()["error"]["type"] == "tenant_suspended"


def test_model_not_permitted_returns_403(env):
    client, _, _, key = env
    body = {**BODY, "model": "some-other-model"}
    response = client.post("/v1/chat/completions", json=body, headers=bearer(key))
    assert response.status_code == 403
    assert response.json()["error"]["type"] == "model_not_permitted"


def test_keys_are_stored_hashed_and_resolve_to_own_tenant():
    store = InMemoryTenantStore()
    tenant_a, key_a = store.add_tenant("a", {"mock-small"})
    tenant_b, key_b = store.add_tenant("b", {"mock-small"})
    assert key_a != key_b
    assert key_a not in store.stored_hashes()
    assert hash_api_key(key_a) in store.stored_hashes()
    assert store.find_by_key(key_a) == tenant_a
    assert store.find_by_key(key_b) == tenant_b


def test_health_is_public(env):
    client, *_ = env
    assert client.get("/health").status_code == 200
