import uuid
from collections.abc import Iterable
from typing import Protocol

from sovereign_ai.identity.keys import generate_api_key, hash_api_key
from sovereign_ai.tenants.models import Tenant


class TenantStore(Protocol):
    def find_by_key(self, api_key: str) -> Tenant | None: ...


class InMemoryTenantStore:
    """Temporary store. Replaced by PostgreSQL in Phase 4."""

    def __init__(self) -> None:
        self._tenants: dict[str, Tenant] = {}
        self._key_index: dict[str, str] = {}  # key hash -> tenant id

    def add_tenant(self, name: str, allowed_models: Iterable[str]) -> tuple[Tenant, str]:
        tenant = Tenant(
            id=f"tnt_{uuid.uuid4().hex[:12]}",
            name=name,
            allowed_models=frozenset(allowed_models),
        )
        api_key = generate_api_key()
        self._tenants[tenant.id] = tenant
        self._key_index[hash_api_key(api_key)] = tenant.id
        return tenant, api_key

    def find_by_key(self, api_key: str) -> Tenant | None:
        tenant_id = self._key_index.get(hash_api_key(api_key))
        return self._tenants.get(tenant_id) if tenant_id else None

    def suspend(self, tenant_id: str) -> None:
        self._tenants[tenant_id] = self._tenants[tenant_id].model_copy(
            update={"status": "suspended"}
        )

    def stored_hashes(self) -> frozenset[str]:
        return frozenset(self._key_index)
