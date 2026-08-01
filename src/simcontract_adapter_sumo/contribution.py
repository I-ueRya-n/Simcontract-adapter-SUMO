"""Map SUMO adapter-local execution evidence to Core contribution records.

This module deliberately lazy-imports the experimental Core API. The adapter
does not vendor or reimplement canonical evidence contracts; it only translates
its local execution record into the public Core-owned contribution surface when
that API is available in the environment.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from importlib import resources
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Mapping

from ._metadata import ADAPTER_ID, ADAPTER_VERSION, SIMULATOR_NAME
from .artifacts import stable_json_digest
from .evidence import ExternalExecutionEvidence

CONTRIBUTION_MAPPING_STATUS = "core_external_contribution_mapping_local"
CONTRIBUTION_LIMITATIONS = (
    "Adapter-local execution evidence is not canonical SimContract evidence.",
    "SUMO remains the authoritative state transition system.",
    "Core validates contribution declarations and artifact lineage, not SUMO physics.",
    "RERUN_ONLY does not imply decision replay, snapshot restore, or full continuation.",
)


class CoreExternalEvidenceApiUnavailable(RuntimeError):
    """Raised when the Core external evidence contribution API is unavailable."""


@dataclass(frozen=True)
class ExternalContributionMappingResult:
    """Result of mapping adapter-local evidence into a Core contribution."""

    contribution: Any
    omitted_metric_names: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation of the mapping result."""
        return {
            "contribution": self.contribution.to_dict(),
            "omitted_metric_names": list(self.omitted_metric_names),
        }


def build_external_execution_contribution(
    evidence: ExternalExecutionEvidence | Mapping[str, Any],
) -> Any:
    """Return a Core-owned ExternalExecutionContribution for SUMO evidence."""
    return map_external_execution_evidence_to_contribution(evidence).contribution


def map_external_execution_evidence_to_contribution(
    evidence: ExternalExecutionEvidence | Mapping[str, Any],
) -> ExternalContributionMappingResult:
    """Map adapter-local evidence to the Core external contribution API."""
    api = _core_external_execution_api()
    data = _evidence_dict(evidence)
    artifacts = _artifact_references(api, data)
    metrics, omitted = _metric_records(api, data, artifacts)
    replay_limitations = tuple(data["replay"].get("limitations", ())) + (
        "No exact decision replay guarantee is declared by this Level-1 adapter.",
        "No full continuation guarantee is declared by this Level-1 adapter.",
    )
    contribution_seed = {
        "adapter_id": data["adapter_identity"]["adapter_id"],
        "adapter_version": data["adapter_identity"]["adapter_version"],
        "record_digest": data["record_digest"],
        "scenario_digest": data["scenario"]["scenario_digest"],
        "command_digest": data["process"]["command_digest"],
    }
    return ExternalContributionMappingResult(
        contribution=api.ExternalExecutionContribution(
            contribution_id=f"sumo-external-contribution:{stable_json_digest(contribution_seed)}",
            adapter_id=data["adapter_identity"]["adapter_id"],
            adapter_version=data["adapter_identity"]["adapter_version"],
            adapter_origin=data["adapter_identity"]["adapter_origin"],
            plugin_manifest_identity=plugin_manifest_identity(),
            upstream_system_name=SIMULATOR_NAME,
            upstream_system_version=data["simulator"]["version"],
            execution_id=f"sumo-execution:{data['record_digest']}",
            scenario_identity=f"scenario-sha256:{data['scenario']['scenario_digest']}",
            configuration_identity=(
                f"configuration-sha256:{data['scenario']['configuration_digest']}"
            ),
            authority=api.ExternalAuthorityDeclaration(
                authority_source=SIMULATOR_NAME,
                authority_scope="external SUMO process state transitions and output artifacts",
                mutation_boundary=(
                    "SUMO applies the declared scenario configuration; the adapter "
                    "does not claim simulator state authority"
                ),
                observation_source="SUMO process outputs captured by the adapter",
                known_secondary_state=(
                    "adapter-local evidence record",
                    "Core-derived canonical external execution record",
                ),
                limitations=(
                    "Core validates declaration completeness and artifact lineage only.",
                    "SUMO remains authoritative for simulator state and generated outputs.",
                ),
            ),
            replay=api.ExternalReplayDeclaration(
                level=api.ExternalReplaySupportLevel.RERUN_ONLY,
                basis=(
                    "Repeated clean SUMO execution from the same bundled scenario "
                    "inputs and declared adapter invocation"
                ),
                validation_reference=f"adapter-local-record:{data['record_digest']}",
                limitations=replay_limitations,
                unsupported_levels=(
                    api.ExternalReplaySupportLevel.DECISION_REPLAY,
                    api.ExternalReplaySupportLevel.SNAPSHOT_RESTORE,
                    api.ExternalReplaySupportLevel.FULL_CONTINUATION,
                ),
            ),
            artifacts=artifacts,
            metrics=metrics,
            limitations=CONTRIBUTION_LIMITATIONS
            + tuple(
                f"Non-scalar adapter metric omitted from Core contribution: {name}"
                for name in omitted
            ),
        ),
        omitted_metric_names=omitted,
    )


def artifact_sources_for_external_execution_evidence(
    evidence: ExternalExecutionEvidence | Mapping[str, Any],
) -> dict[str, Any]:
    """Return Core ingestion artifact sources for a local SUMO evidence record."""
    api = _core_external_bundle_api()
    data = _evidence_dict(evidence)
    working_directory = Path(data["process"]["working_directory"])
    output_root = working_directory.parent
    sources: dict[str, Any] = {}

    for name in sorted(data["scenario"]["input_artifacts"]):
        artifact_id = _artifact_id("sumo-input", name)
        sources[artifact_id] = api.ExternalArtifactSource.local_file(
            artifact_id,
            working_directory / name,
        )
    for name, record in sorted(data["outputs"]["output_artifacts"].items()):
        artifact_id = _artifact_id("sumo-output", name)
        sources[artifact_id] = api.ExternalArtifactSource.local_file(
            artifact_id,
            output_root / record["path"],
        )
    for artifact_id, record in _process_log_artifact_records(data).items():
        sources[artifact_id] = api.ExternalArtifactSource.local_file(
            artifact_id,
            output_root / record["path"],
        )
    return sources


def plugin_manifest_identity() -> str:
    """Return the package plugin manifest content identity."""
    manifest = resources.files("simcontract_adapter_sumo").joinpath(
        "simcontract-plugin.json"
    )
    digest = sha256(manifest.read_bytes()).hexdigest()
    return f"plugin-manifest-sha256:{digest}"


def _core_external_execution_api() -> SimpleNamespace:
    try:
        from simcontract.experimental import (  # type: ignore[import-not-found]
            ExternalArtifactConfidentialityClass,
            ExternalArtifactLocationKind,
            ExternalArtifactReference,
            ExternalAuthorityDeclaration,
            ExternalExecutionContribution,
            ExternalMetricNormalizationStatus,
            ExternalMetricRecord,
            ExternalRedactionStatus,
            ExternalReplayDeclaration,
            ExternalReplaySupportLevel,
        )
    except Exception as exc:  # pragma: no cover - depends on local Core checkout
        raise CoreExternalEvidenceApiUnavailable(
            "simcontract.experimental external execution APIs are required for "
            "SUMO contribution mapping. Use the local product-ingestion Core "
            "worktree or a future Core release that includes the provisional API."
        ) from exc
    return SimpleNamespace(
        ExternalArtifactConfidentialityClass=ExternalArtifactConfidentialityClass,
        ExternalArtifactLocationKind=ExternalArtifactLocationKind,
        ExternalArtifactReference=ExternalArtifactReference,
        ExternalAuthorityDeclaration=ExternalAuthorityDeclaration,
        ExternalExecutionContribution=ExternalExecutionContribution,
        ExternalMetricNormalizationStatus=ExternalMetricNormalizationStatus,
        ExternalMetricRecord=ExternalMetricRecord,
        ExternalRedactionStatus=ExternalRedactionStatus,
        ExternalReplayDeclaration=ExternalReplayDeclaration,
        ExternalReplaySupportLevel=ExternalReplaySupportLevel,
    )


def _core_external_bundle_api() -> SimpleNamespace:
    try:
        from simcontract.experimental import ExternalArtifactSource  # type: ignore[import-not-found]
    except Exception as exc:  # pragma: no cover - depends on local Core checkout
        raise CoreExternalEvidenceApiUnavailable(
            "simcontract.experimental bundle ingestion APIs are required for "
            "SUMO artifact source mapping."
        ) from exc
    return SimpleNamespace(ExternalArtifactSource=ExternalArtifactSource)


def _evidence_dict(evidence: ExternalExecutionEvidence | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(evidence, ExternalExecutionEvidence):
        return evidence.to_dict()
    return dict(evidence)


def _artifact_references(api: SimpleNamespace, data: Mapping[str, Any]) -> tuple[Any, ...]:
    references: list[Any] = []
    for name, record in sorted(data["scenario"]["input_artifacts"].items()):
        references.append(
            _artifact_reference(
                api,
                artifact_id=_artifact_id("sumo-input", name),
                role="scenario-input",
                record=record,
                bundle_path=f"inputs/{name}",
                media_type=_media_type(name),
            )
        )
    for name, record in sorted(data["outputs"]["output_artifacts"].items()):
        references.append(
            _artifact_reference(
                api,
                artifact_id=_artifact_id("sumo-output", name),
                role="sumo-output",
                record=record,
                bundle_path=f"outputs/{name}",
                media_type=_media_type(name),
            )
        )
    for artifact_id, record in _process_log_artifact_records(data).items():
        references.append(
            _artifact_reference(
                api,
                artifact_id=artifact_id,
                role="process-log",
                record=record,
                bundle_path=f"process/{Path(record['path']).name}",
                media_type="text/plain",
            )
        )
    return tuple(references)


def _artifact_reference(
    api: SimpleNamespace,
    *,
    artifact_id: str,
    role: str,
    record: Mapping[str, Any],
    bundle_path: str,
    media_type: str,
) -> Any:
    return api.ExternalArtifactReference(
        artifact_id=artifact_id,
        role=role,
        sha256=str(record["sha256"]),
        size_bytes=int(record["size_bytes"]),
        media_type=media_type,
        location_kind=api.ExternalArtifactLocationKind.BUNDLE_RELATIVE_PATH,
        bundle_relative_path_or_uri=bundle_path,
        confidentiality_class=api.ExternalArtifactConfidentialityClass.PUBLIC,
        redaction_status=api.ExternalRedactionStatus.REDACTION_NOT_REQUIRED,
        embedded=False,
        bounded_preview=str(record.get("preview", ""))[:2048],
    )


def _metric_records(
    api: SimpleNamespace,
    data: Mapping[str, Any],
    artifacts: tuple[Any, ...],
) -> tuple[tuple[Any, ...], tuple[str, ...]]:
    artifact_ids = {artifact.artifact_id for artifact in artifacts}
    source_artifact_id = (
        "sumo-output-tripinfo.xml"
        if "sumo-output-tripinfo.xml" in artifact_ids
        else next(iter(sorted(artifact_ids)), "")
    )
    metrics: list[Any] = []
    omitted: list[str] = []
    for name, value in sorted(data["outputs"]["normalized_metrics"].items()):
        if not _core_metric_scalar(value):
            omitted.append(str(name))
            continue
        metrics.append(
            api.ExternalMetricRecord(
                name=str(name),
                value=value,
                unit=_metric_unit(str(name)),
                definition_id=f"simcontract.sumo.metrics.{name}.v1",
                measurement_stage="post_execution",
                source_artifact_id=source_artifact_id,
                normalization_status=api.ExternalMetricNormalizationStatus.NORMALIZED,
                limitations=(),
            )
        )
    return tuple(metrics), tuple(omitted)


def _process_log_artifact_records(data: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    return {
        "sumo-process-stdout": data["process"]["stdout_artifact"],
        "sumo-process-stderr": data["process"]["stderr_artifact"],
    }


def _artifact_id(prefix: str, name: str) -> str:
    return f"{prefix}-{Path(name).name}"


def _core_metric_scalar(value: Any) -> bool:
    return isinstance(value, (str, int, float, bool)) or value is None


def _metric_unit(name: str) -> str:
    if name.endswith("_seconds"):
        return "s"
    if name.endswith("_meters"):
        return "m"
    if name == "vehicle_count":
        return "vehicles"
    return "1"


def _media_type(name: str) -> str:
    suffix = Path(name).suffix.lower()
    if suffix == ".xml":
        return "application/xml"
    if suffix == ".json":
        return "application/json"
    if suffix in {".txt", ".cfg", ".sumocfg"}:
        return "text/plain"
    return "application/octet-stream"


__all__ = [
    "CONTRIBUTION_LIMITATIONS",
    "CONTRIBUTION_MAPPING_STATUS",
    "CoreExternalEvidenceApiUnavailable",
    "ExternalContributionMappingResult",
    "artifact_sources_for_external_execution_evidence",
    "build_external_execution_contribution",
    "map_external_execution_evidence_to_contribution",
    "plugin_manifest_identity",
]
