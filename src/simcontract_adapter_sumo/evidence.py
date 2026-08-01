"""Adapter-local external execution evidence for SUMO runs."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import json
from typing import Any

from ._metadata import ADAPTER_DISTRIBUTION, ADAPTER_ID, ADAPTER_VERSION, SIMULATOR_NAME
from .artifacts import stable_json_digest
from .provenance import upstream_sumo_provenance

EVIDENCE_SCHEMA = "simcontract-adapter-sumo.external-execution-record.v1"


def required_evidence_identity_fields() -> tuple[str, ...]:
    """Return identity fields required before SUMO evidence is accepted."""
    return (
        "adapter_id",
        "adapter_version",
        "adapter_origin",
        "adapter_distribution",
        "simulator_name",
        "simulator_version",
        "simulator_executable",
        "scenario_id",
        "scenario_digest",
        "configuration_digest",
        "input_artifact_hashes",
        "command_digest",
        "intervention_identity",
        "process_execution_result",
        "output_artifact_hashes",
        "normalized_metrics",
        "replay_support_declaration",
    )


def adapter_identity_record() -> dict[str, Any]:
    """Return adapter identity fields for future evidence records."""
    return {
        "adapter_id": ADAPTER_ID,
        "adapter_version": ADAPTER_VERSION,
        "adapter_origin": "third_party_open_source",
        "adapter_distribution": ADAPTER_DISTRIBUTION,
    }


@dataclass(frozen=True)
class ExternalExecutionEvidence:
    """Adapter-local evidence record for one external SUMO execution."""

    schema: str
    record_digest: str
    canonical_simcontract_evidence: bool
    invocation: dict[str, Any]
    adapter_identity: dict[str, Any]
    upstream_provenance: dict[str, Any]
    simulator: dict[str, Any]
    scenario: dict[str, Any]
    intervention: dict[str, Any]
    process: dict[str, Any]
    outputs: dict[str, Any]
    replay: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)

    def write_json(self, path: Path) -> Path:
        """Write the evidence record to JSON and return the path."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return path


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_external_execution_evidence(
    *,
    invocation: dict[str, Any],
    simulator: dict[str, Any],
    scenario_id: str,
    scenario_version: str,
    scenario_digest: str,
    scenario_root: Path,
    process: dict[str, Any],
    output_artifacts: dict[str, Any],
    normalized_metrics: dict[str, Any],
) -> ExternalExecutionEvidence:
    """Build an adapter-local evidence record for a supervised SUMO run."""
    intervention = _read_json(scenario_root / "intervention.json")
    scenario = {
        "scenario_id": scenario_id,
        "scenario_version": scenario_version,
        "scenario_digest": scenario_digest,
        "configuration_file": "minimal.sumocfg",
        "configuration_digest": output_artifacts["input_artifacts"]["minimal.sumocfg"]["sha256"],
        "input_artifacts": output_artifacts["input_artifacts"],
        "provenance": _read_json(scenario_root / "provenance.json"),
    }
    outputs = {
        "output_artifacts": output_artifacts["output_artifacts"],
        "normalized_metrics": normalized_metrics,
    }
    replay = {
        "declared_level": "RERUN_ONLY",
        "validated": False,
        "limitations": [
            "This record supports rerunning the scenario from a clean SUMO start.",
            "It does not restore a native mid-run SUMO process snapshot.",
            "Decision replay and replay validation are pending W3-D.",
        ],
    }
    payload = {
        "schema": EVIDENCE_SCHEMA,
        "canonical_simcontract_evidence": False,
        "invocation": invocation,
        "adapter_identity": adapter_identity_record(),
        "upstream_provenance": upstream_sumo_provenance(),
        "simulator": simulator,
        "scenario": scenario,
        "intervention": intervention,
        "process": process,
        "outputs": outputs,
        "replay": replay,
    }
    record_digest = stable_json_digest(payload)
    return ExternalExecutionEvidence(record_digest=record_digest, **payload)
