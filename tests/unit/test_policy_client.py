import httpx
import pytest

from sovereign_ai.policies.client import OpaClient, PolicyUnavailable

INPUT = {"tenant": {"id": "tnt_1"}}


def make_client(handler) -> OpaClient:
    return OpaClient("http://opa.test", 0.5, transport=httpx.MockTransport(handler))


@pytest.mark.anyio
async def test_allow_decision_and_request_shape():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["path"] = request.url.path
        seen["body"] = request.content
        return httpx.Response(200, json={"result": {"allow": True, "deny": []}})

    decision = await make_client(handler).decide(INPUT)
    assert decision.allowed is True
    assert decision.reasons == ()
    assert seen["path"] == "/v1/data/sovereignai/routing"
    assert b'"input"' in seen["body"]


@pytest.mark.anyio
async def test_deny_decision_carries_reasons():
    payload = {"result": {"allow": False, "deny": ["unknown_classification", "missing_tenant"]}}
    client = make_client(lambda request: httpx.Response(200, json=payload))
    decision = await client.decide(INPUT)
    assert decision.allowed is False
    assert decision.reasons == ("missing_tenant", "unknown_classification")


@pytest.mark.anyio
async def test_connection_error_fails_closed():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("opa is down")

    with pytest.raises(PolicyUnavailable):
        await make_client(handler).decide(INPUT)


@pytest.mark.anyio
async def test_timeout_fails_closed():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("opa too slow")

    with pytest.raises(PolicyUnavailable):
        await make_client(handler).decide(INPUT)


@pytest.mark.anyio
async def test_http_500_fails_closed():
    client = make_client(lambda request: httpx.Response(500))
    with pytest.raises(PolicyUnavailable):
        await client.decide(INPUT)


@pytest.mark.anyio
async def test_garbage_body_fails_closed():
    client = make_client(lambda request: httpx.Response(200, content=b"not json"))
    with pytest.raises(PolicyUnavailable):
        await client.decide(INPUT)


@pytest.mark.anyio
async def test_missing_result_fails_closed():
    client = make_client(lambda request: httpx.Response(200, json={}))
    with pytest.raises(PolicyUnavailable):
        await client.decide(INPUT)


@pytest.mark.anyio
async def test_allow_with_deny_reasons_is_denied():
    payload = {"result": {"allow": True, "deny": ["external_provider_not_permitted"]}}
    client = make_client(lambda request: httpx.Response(200, json=payload))
    decision = await client.decide(INPUT)
    assert decision.allowed is False
