package sovereignai.routing

import rego.v1

# Basic routing policy (Phase 1). Country rules are added in Phase 5.
# Default is deny; anything missing or unrecognised is also denied (fail closed).

known_classifications := {"PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"}

known_provider_types := {"mock", "local", "external"}

default allow := false

allow if count(deny) == 0

deny contains "missing_tenant" if {
	not input.tenant.id
}

deny contains "unknown_classification" if {
	not input.classification in known_classifications
}

deny contains "unknown_provider_type" if {
	not input.provider.type in known_provider_types
}

deny contains "external_provider_not_permitted" if {
	input.provider.type == "external"
	not input.tenant.external_allowed
}

deny contains "restricted_data_must_stay_local" if {
	input.classification == "RESTRICTED"
	input.provider.type == "external"
}
