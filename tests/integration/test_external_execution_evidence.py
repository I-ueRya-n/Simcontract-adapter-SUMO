import json
import shutil

import pytest

from simcontract_adapter_sumo import ADAPTER_ID, ADAPTER_VERSION, run_minimal_sumo_scenario
from simcontract_adapter_sumo.evidence import EVIDENCE_SCHEMA
from simcontract_adapter_sumo.errors import ExecutionDependencyError


def test_run_minimal_sumo_scenario_emits_adapter_local_evidence(tmp_path):
    if shutil.which("sumo") is None:
        pytest.skip("SUMO binary is not available on PATH")

    evidence = run_minimal_sumo_scenario(tmp_path / "run", timeout_seconds=20)
    data = evidence.to_dict()

    assert data["schema"] == EVIDENCE_SCHEMA
    assert data["canonical_simcontract_evidence"] is False
    assert len(data["record_digest"]) == 64
    assert data["adapter_identity"]["adapter_id"] == ADAPTER_ID
    assert data["adapter_identity"]["adapter_version"] == ADAPTER_VERSION
    assert data["simulator"]["name"] == "Eclipse SUMO"
    assert data["simulator"]["version"].startswith("Eclipse SUMO sumo")
    assert data["scenario"]["scenario_id"] == "minimal_tls_v1"
    assert len(data["scenario"]["scenario_digest"]) == 64
    assert data["intervention"]["intervention_id"] == "fixed_tls_baseline_v1"
    assert data["process"]["ok"] is True
    assert data["process"]["termination_reason"] == "COMPLETED"
    assert len(data["process"]["command_digest"]) == 64
    assert set(data["process"]["produced_artifacts"]) == {"summary.xml", "stats.xml", "tripinfo.xml"}
    assert data["outputs"]["normalized_metrics"]["vehicle_count"] == 2
    assert data["outputs"]["normalized_metrics"]["vehicle_ids"] == ["veh_east_0", "veh_west_0"]
    assert data["replay"]["declared_level"] == "RERUN_ONLY"
    assert data["replay"]["validated"] is False

    path = evidence.write_json(tmp_path / "evidence" / "external-execution.json")
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["record_digest"] == data["record_digest"]


def test_run_minimal_sumo_scenario_reports_missing_binary(tmp_path):
    with pytest.raises(ExecutionDependencyError):
        run_minimal_sumo_scenario(tmp_path / "run", sumo_binary="/missing/sumo")
