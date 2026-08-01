import json
from pathlib import Path

from simcontract_adapter_sumo import ADAPTER_ID, ADAPTER_VERSION
from simcontract_adapter_sumo._metadata import CORE_TESTED_COMMIT, ENTRY_POINT_GROUP

ROOT = Path(__file__).resolve().parents[2]


def _load_manifest(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_metadata_constants_pin_core_baseline():
    assert ADAPTER_ID == "org.simcontract.sumo.level1"
    assert ADAPTER_VERSION == "0.1.0-alpha.1"
    assert ENTRY_POINT_GROUP == "simcontract.adapters"
    assert CORE_TESTED_COMMIT == "c2993f737057a471785162a3bdf5ff986ee07db6"


def test_root_and_packaged_plugin_manifests_match():
    root_manifest = _load_manifest(ROOT / "simcontract-plugin.json")
    package_manifest = _load_manifest(
        ROOT / "src" / "simcontract_adapter_sumo" / "simcontract-plugin.json"
    )

    assert root_manifest == package_manifest
    assert root_manifest["plugin_id"] == ADAPTER_ID
    assert root_manifest["contract_version"] == "1.0.0"
    assert root_manifest["core"]["tested_commit"] == CORE_TESTED_COMMIT
    assert root_manifest["status"]["deterministic_public_scenario"] == "implemented_w3_b"
    assert "adapter_identity" in root_manifest["expected_evidence"]
    assert "external_execution_contribution" in root_manifest["expected_evidence"]
    assert root_manifest["status"]["process_execution"] == "implemented_w3_c"
    assert (
        root_manifest["status"]["external_execution_contribution_mapping"]
        == "implemented_w4_local"
    )
    assert root_manifest["status"]["canonical_core_evidence"] == "core_ingestion_required"
    assert root_manifest["status"]["replay_validation"] == "implemented_w3_d"


def test_pyproject_declares_adapter_entry_point_and_package_data():
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

    assert '[project.entry-points."simcontract.adapters"]' in text
    assert '"org.simcontract.sumo.level1" = "simcontract_adapter_sumo:make_adapter"' in text
    assert 'simcontract_adapter_sumo = ["simcontract-plugin.json", "scenarios/minimal/*"]' in text
