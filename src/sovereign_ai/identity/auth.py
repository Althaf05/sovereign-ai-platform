from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from sovereign_ai.gateway.errors import GatewayError
from sovereign_ai.tenants.models import Tenant
from sovereign_ai.tenants.store import TenantStore

bearer_scheme = HTTPBearer(auto_error=False)


def get_tenant_store(request: Request) -> TenantStore:
    return request.app.state.tenant_store


def current_tenant(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    store: Annotated[TenantStore, Depends(get_tenant_store)],
) -> Tenant:
    challenge = {"WWW-Authenticate": "Bearer"}
    if credentials is None:
        raise GatewayError(
            401, "invalid_api_key", "Missing API key. Send 'Authorization: Bearer <key>'.", challenge
        )
    tenant = store.find_by_key(credentials.credentials)
    if tenant is None:
        raise GatewayError(401, "invalid_api_key", "Invalid API key.", challenge)
    if tenant.status != "active":
        raise GatewayError(403, "tenant_suspended", "This tenant is suspended.")
    return tenant
