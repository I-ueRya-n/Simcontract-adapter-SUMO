from dataclasses import dataclass

from simcontract_adapter_sumo import ADAPTER_ID, ADAPTER_VERSION, SumoLevel1Adapter


@dataclass(frozen=True)
class FakeDomainManifest:
    domain_id: str
    domain_version: str
    contract_version: str
    origin: str
    roles: tuple
    stage_order: tuple[int, ...]
    scenario_ids: tuple[str, ...]


def test_adapter_manifest_uses_injected_core_manifest_type():
    adapter = SumoLevel1Adapter(FakeDomainManifest)

    manifest = adapter.manifest

    assert manifest.domain_id == ADAPTER_ID
    assert manifest.domain_version == ADAPTER_VERSION
    assert manifest.contract_version == "1.0.0"
    assert manifest.origin == "third_party_open_source"
    assert manifest.scenario_ids == ("minimal_tls_v1",)


def test_adapter_capability_declaration_is_scaffold_only():
    adapter = SumoLevel1Adapter(FakeDomainManifest)

    capabilities = adapter.capabilities()

    assert capabilities["adapter_id"] == ADAPTER_ID
    assert capabilities["supports"]["static_manifest"] is True
    assert capabilities["supports"]["deterministic_public_scenario"] is True
    assert capabilities["supports"]["process_execution"] is True
    assert capabilities["supports"]["adapter_local_evidence_emission"] is True
    assert capabilities["supports"]["canonical_evidence_emission"] is False
    assert capabilities["replay"]["declared_level"] == "RERUN_ONLY"
    assert capabilities["replay"]["supported"] is True
    # A static, context-free capability declaration must never assert that a
    # specific execution was validated -- only a real RerunValidationReport
    # (validate_minimal_rerun()) can establish that. See docs/replay-support.md.
    assert capabilities["replay"]["validated"] is False
    assert "SNAPSHOT_RESTORE" in capabilities["replay"]["unsupported_levels"]


def test_capability_declaration_validated_is_false_across_repeated_calls():
    """A fresh process calling capabilities() repeatedly, with no execution
    ever performed, must always report validated: false -- never become true
    on its own."""
    adapter = SumoLevel1Adapter(FakeDomainManifest)

    results = [adapter.capabilities()["replay"]["validated"] for _ in range(5)]

    assert results == [False] * 5

