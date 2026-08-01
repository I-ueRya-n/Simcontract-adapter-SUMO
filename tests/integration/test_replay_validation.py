import shutil

import pytest

from simcontract_adapter_sumo.replay import validate_minimal_rerun


def test_minimal_scenario_clean_rerun_validation(tmp_path):
    if shutil.which("sumo") is None:
        pytest.skip("SUMO binary is not available on PATH")

    report = validate_minimal_rerun(tmp_path / "rerun", timeout_seconds=20)
    data = report.to_dict()

    assert report.ok is True
    assert data["declared_level"] == "RERUN_ONLY"
    assert data["scenario_digest_equal"] is True
    assert data["normalized_metrics_equal"] is True
    assert data["output_artifact_names_equal"] is True
    assert "SNAPSHOT_RESTORE" in data["unsupported_levels"]
    assert "FULL_CONTINUATION" in data["unsupported_levels"]
