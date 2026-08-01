from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from simcontract_adapter_sumo import (
    artifact_sources_for_external_execution_evidence,
    build_external_execution_contribution,
    run_minimal_sumo_scenario,
)

simcontract_experimental = pytest.importorskip(
    "simcontract.experimental",
    reason="Core product-ingestion experimental API is not on PYTHONPATH",
)


def _read_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def test_real_sumo_run_maps_to_canonical_bundle_and_verifies(tmp_path):
    if shutil.which("sumo") is None:
        pytest.skip("SUMO binary is not available on PATH")

    evidence = run_minimal_sumo_scenario(tmp_path / "run", timeout_seconds=20)
    contribution = build_external_execution_contribution(evidence)
    sources = artifact_sources_for_external_execution_evidence(evidence)

    validation = simcontract_experimental.validate_external_execution_contribution(
        contribution
    )
    assert validation.status is simcontract_experimental.ExternalContributionStatus.ACCEPTED

    ingestion = simcontract_experimental.ingest_external_execution_contribution(
        contribution,
        destination=tmp_path / "canonical-bundles",
        artifact_sources=sources,
    )
    assert ingestion.status is (
        simcontract_experimental.ExternalContributionBundleIngestionStatus.INGESTED
    )
    assert ingestion.final_bundle_path is not None

    verification = simcontract_experimental.verify_external_execution_bundle(
        ingestion.final_bundle_path
    )
    assert verification.status is simcontract_experimental.ExternalBundleVerificationStatus.VERIFIED

    bundle = Path(ingestion.final_bundle_path)
    manifest = _read_json(bundle / "manifest.json")
    record = _read_json(bundle / "records" / "external_execution.json")
    canonical = record["canonical_record"]

    assert manifest["bundle_id"] == ingestion.bundle_id
    assert canonical["adapter_id"] == "org.simcontract.sumo.level1"
    assert canonical["upstream_system_name"] == "Eclipse SUMO"
    assert canonical["authority"]["authority_source"] == "Eclipse SUMO"
    assert canonical["replay_level"] == "RERUN_ONLY"
    assert canonical["replay"]["unsupported_levels"] == [
        "DECISION_REPLAY",
        "SNAPSHOT_RESTORE",
        "FULL_CONTINUATION",
    ]
    manifest_text = (bundle / "manifest.json").read_text(encoding="utf-8")
    record_text = (bundle / "records" / "external_execution.json").read_text(
        encoding="utf-8"
    )
    assert str(tmp_path) not in manifest_text
    assert str(tmp_path) not in record_text
