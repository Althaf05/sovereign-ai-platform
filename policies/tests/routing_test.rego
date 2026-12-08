package sovereignai.routing_test

import data.sovereignai.routing
import rego.v1

base := {
	"tenant": {"id": "tnt_1", "external_allowed": false},
	"classification": "PUBLIC",
	"provider": {"name": "mock", "type": "mock"},
}

external := {"name": "ext", "type": "external"}

test_mock_provider_allowed if {
	routing.allow with input as base
}

test_external_denied_without_tenant_permission if {
	inp := object.union(base, {"provider": external})
	not routing.allow with input as inp
	"external_provider_not_permitted" in routing.deny with input as inp
}

test_external_public_allowed_when_tenant_permits if {
	inp := object.union(base, {"provider": external, "tenant": {"id": "tnt_1", "external_allowed": true}})
	routing.allow with input as inp
}

test_restricted_external_denied_even_if_tenant_permits if {
	inp := object.union(base, {
		"provider": external,
		"classification": "RESTRICTED",
		"tenant": {"id": "tnt_1", "external_allowed": true},
	})
	not routing.allow with input as inp
	"restricted_data_must_stay_local" in routing.deny with input as inp
}

test_unknown_classification_denied if {
	inp := object.union(base, {"classification": "SECRET"})
	not routing.allow with input as inp
	"unknown_classification" in routing.deny with input as inp
}

test_empty_input_denied if {
	not routing.allow with input as {}
}
