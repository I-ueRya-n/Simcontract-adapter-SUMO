from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
from typing import Any

import pytest

from simcontract_adapter_sumo import ADAPTER_ID, ADAPTER_VERSION
from simcontract_adapter_sumo.artifacts import artifact_record
from simcontract_adapter_sumo.contribution import (
    CONTRIBUTION_MAPPING_STATUS,
    artifact_sources_for_external_execution_evidence,
    build_external_execution_contribution,
    map_external_execution_evidence_to_contribution,
    plugin_manifest_identity,
)
from simcontract_adapter_sumo.evidence import EVIDENCE_SCHEMA

simcontract_experimental = pytest.importorskip(
    "simcontract.experimental",
    reason="Core product-ingestion experimental API is not on PYTHONPATH",
)


def _write(path: Path, content: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def _digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _synthetic_evidence(tmp_path: Path) -> dict[str, Any]:
    scenario_dir = tmp_path / "run" / "scenario"
    artifacts_dir = tmp_path / "run" / "artifacts"
    _write(scenario_dir / "minimal.sumocfg", b"<configuration/>\n")
    _write(scenario_dir / "minimal.net.xml", b"<net/>\n")
    _write(artifacts_dir / "summary.xml", b"<summary/>\n")
    _write(artifacts_dir / "stats.xml", b"<stats/>\n")
    _write(artifacts_dir / "tripinfo.xml", b"<tripinfos/>\n")
    _write(artifacts_dir / "sumo.stdout.txt", b"sumo stdout\n")
    _write(artifacts_dir / "sumo.stderr.txt", b"")
    input_artifacts = {
        name: artifact_record(scenario_dir / name, scenario_dir).to_dict()
        for name in ("minimal.sumocfg", "minimal.net.xml")
    }
    output_artifacts = {
        name: artifact_record(artifacts_dir / name, tmp_path / "run").to_dict()
        for name in ("summary.xml", "stats.xml", "tripinfo.xml")
    }
    payload = {
        "schema": EVIDENCE_SCHEMA,
        "record_digest": _digest(artifacts_dir / "tripinfo.xml"),
        "canonical_simcontract_evidence": False,
        "invocation": {
            "invocation_authority": "simcontract-adapter-sumo",
            "invocation_mode": "test-fixture",
        },
        "adapter_identity": {
            "adapter_id": ADAPTER_ID,
            "adapter_version": ADAPTER_VERSION,
            "adapter_origin": "third_party_open_source",
            "adapter_distribution": "simcontract-adapter-sumo",
        },
        "upstream_provenance": {"project_name": "Eclipse SUMO"},
        "simulator": {
            "name": "Eclipse SUMO",
            "executable": "sumo",
            "version": "Eclipse SUMO sumo Version 1.27.1",
        },
        "scenario": {
            "scenario_id": "minimal_tls_v1",
            "scenario_version": "1",
            "scenario_digest": "a" * 64,
            "configuration_file": "minimal.sumocfg",
            "configuration_digest": input_artifacts["minimal.sumocfg"]["sha256"],
            "input_artifacts": input_artifacts,
            "provenance": {"origin": "synthetic_public_fixture"},
        },
        "intervention": {"intervention_id": "fixed_tls_baseline_v1"},
        "process": {
            "ok": True,
            "command_digest": "b" * 64,
            "working_directory": str(scenario_dir),
            "stdout_artifact": artifact_record(
                artifacts_dir / "sumo.stdout.txt",
                tmp_path / "run",
            ).to_dict(),
            "stderr_artifact": artifact_record(
                artifacts_dir / "sumo.stderr.txt",
                tmp_path / "run",
            ).to_dict(),
        },
        "outputs": {
            "output_artifacts": output_artifacts,
            "normalized_metrics": {
                "vehicle_count": 2,
                "vehicle_ids": ["veh_east_0", "veh_west_0"],
                "mean_duration_seconds": 42.0,
            },
        },
        "replay": {
            "declared_level": "RERUN_ONLY",
            "validated": True,
            "limitations": [
                "No native snapshot restore is implemented.",
                "No decision replay guarantee is implemented.",
            ],
        },
    }
    return json.loads(json.dumps(payload))


def test_adapter_local_evidence_maps_to_core_contribution(tmp_path):
    evidence = _synthetic_evidence(tmp_path)

    result = map_external_execution_evidence_to_contribution(evidence)
    contribution = result.contribution
    report = simcontract_experimental.validate_external_execution_contribution(
        contribution
    )

    assert CONTRIBUTION_MAPPING_STATUS == "core_external_contribution_mapping_local"
    assert report.status is simcontract_experimental.ExternalContributionStatus.ACCEPTED
    assert contribution.adapter_id == ADAPTER_ID
    assert contribution.adapter_version == ADAPTER_VERSION
    assert contribution.upstream_system_name == "Eclipse SUMO"
    assert contribution.replay.level is simcontract_experimental.ExternalReplaySupportLevel.RERUN_ONLY
    assert "vehicle_ids" in result.omitted_metric_names
    assert "sumo-output-tripinfo.xml" in {artifact.artifact_id for artifact in contribution.artifacts}
    assert all(
        not artifact.bundle_relative_path_or_uri.startswith("/")
        for artifact in contribution.artifacts
    )


def test_build_external_execution_contribution_is_core_owned_type(tmp_path):
    contribution = build_external_execution_contribution(_synthetic_evidence(tmp_path))

    assert isinstance(
        contribution,
        simcontract_experimental.ExternalExecutionContribution,
    )
    assert contribution.plugin_manifest_identity == plugin_manifest_identity()
    assert contribution.scenario_identity == "scenario-sha256:" + "a" * 64


def test_artifact_sources_match_contribution_artifact_ids(tmp_path):
    evidence = _synthetic_evidence(tmp_path)
    contribution = build_external_execution_contribution(evidence)
    sources = artifact_sources_for_external_execution_evidence(evidence)

    assert set(sources) == {artifact.artifact_id for artifact in contribution.artifacts}
    assert all(source.local_path for source in sources.values())
    assert all(Path(source.local_path).exists() for source in sources.values())
