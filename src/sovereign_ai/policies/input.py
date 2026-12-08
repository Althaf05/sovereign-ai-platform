from typing import Any

from sovereign_ai.routing.providers import Provider
from sovereign_ai.tenants.models import Tenant

# Placeholder until the effective classification is computed server-side
# (from retrieved documents and tenant policy, Phases 3 and 5).
DEFAULT_CLASSIFICATION = "INTERNAL"


def build_routing_input(tenant: Tenant, provider: Provider) -> dict[str, Any]:
    """Describe the request to OPA. Never include prompt text."""
    return {
        "tenant": {"id": tenant.id, "external_allowed": tenant.external_allowed},
        "classification": DEFAULT_CLASSIFICATION,
        "provider": {"name": provider.name, "type": provider.provider_type},
    }
