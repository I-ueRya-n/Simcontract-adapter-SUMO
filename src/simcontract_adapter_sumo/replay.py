"""Rerun validation and replay limitation declarations for SUMO Level-1."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .process import run_minimal_sumo_scenario

REPLAY_LEVEL_NONE = "NONE"
REPLAY_LEVEL_RERUN_ONLY = "RERUN_ONLY"
REPLAY_LEVEL_DECISION_REPLAY = "DECISION_REPLAY"
REPLAY_LEVEL_SNAPSHOT_RESTORE = "SNAPSHOT_RESTORE"
REPLAY_LEVEL_FULL_CONTINUATION = "FULL_CONTINUATION"

UNSUPPORTED_REPLAY_SEMANTICS = (
    REPLAY_LEVEL_DECISION_REPLAY,
    REPLAY_LEVEL_SNAPSHOT_RESTORE,
    REPLAY_LEVEL_FULL_CONTINUATION,
)


def replay_support_declaration(*, validated: bool = False) -> dict[str, Any]:
    """Return the conservative replay support declaration for Level-1 SUMO.

    `supported` is a static, honest capability claim: this adapter implements
    RERUN_ONLY replay. `validated` must default to False and must never be
    asserted True by a static, context-free caller (such as
    capability_declaration()). It may only be True when the caller has an
    actual, currently-computed runtime rerun-validation result in hand --
    see validate_minimal_rerun()/RerunValidationReport, which is the sole
    source that can establish verified replay validation.
    """
    return {
        "declared_level": REPLAY_LEVEL_RERUN_ONLY,
        "supported": True,
        "validated": validated,
        "validation_scope": "minimal_tls_v1 clean rerun normalized-metric equivalence",
        "unsupported_levels": UNSUPPORTED_REPLAY_SEMANTICS,
        "limitations": (
            "Rerun validation starts a fresh SUMO process from the same scenario inputs.",
            "Raw simulator output files are not required to be byte-for-byte identical.",
            "Decision replay is not implemented in this package version.",
            "Native mid-run SUMO snapshot restore is not implemented.",
            "Full continuation from a captured simulator process state is not implemented.",
        ),
    }


@dataclass(frozen=True)
class RerunValidationReport:
    """Validation result for two clean reruns of the minimal scenario."""

    ok: bool
    declared_level: str
    validation_scope: str
    first_record_digest: str
    second_record_digest: str
    scenario_digest_equal: bool
    normalized_metrics_equal: bool
    output_artifact_names_equal: bool
    raw_output_digests_equal: bool
    unsupported_levels: tuple[str, ...]
    limitations: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)


def _output_digests(evidence: dict[str, Any]) -> dict[str, str]:
    artifacts = evidence["outputs"]["output_artifacts"]
    return {name: record["sha256"] for name, record in artifacts.items()}


def validate_minimal_rerun(output_dir: Path, *, timeout_seconds: float = 20) -> RerunValidationReport:
    """Run the minimal scenario twice and compare rerun-admissible outputs."""
    first = run_minimal_sumo_scenario(output_dir / "first", timeout_seconds=timeout_seconds).to_dict()
    second = run_minimal_sumo_scenario(output_dir / "second", timeout_seconds=timeout_seconds).to_dict()
    first_digests = _output_digests(first)
    second_digests = _output_digests(second)
    scenario_digest_equal = first["scenario"]["scenario_digest"] == second["scenario"]["scenario_digest"]
    normalized_metrics_equal = (
        first["outputs"]["normalized_metrics"] == second["outputs"]["normalized_metrics"]
    )
    output_artifact_names_equal = set(first_digests) == set(second_digests)
    raw_output_digests_equal = first_digests == second_digests
    # Only declared_level/validation_scope/unsupported_levels/limitations are
    # read from this declaration below -- `validated` itself is never copied
    # into RerunValidationReport, which carries its own independently
    # computed `ok` field instead. No argument is passed here on purpose.
    declaration = replay_support_declaration()
    ok = (
        first["process"]["ok"]
        and second["process"]["ok"]
        and scenario_digest_equal
        and normalized_metrics_equal
        and output_artifact_names_equal
    )
    return RerunValidationReport(
        ok=ok,
        declared_level=declaration["declared_level"],
        validation_scope=declaration["validation_scope"],
        first_record_digest=first["record_digest"],
        second_record_digest=second["record_digest"],
        scenario_digest_equal=scenario_digest_equal,
        normalized_metrics_equal=normalized_metrics_equal,
        output_artifact_names_equal=output_artifact_names_equal,
        raw_output_digests_equal=raw_output_digests_equal,
        unsupported_levels=tuple(declaration["unsupported_levels"]),
        limitations=tuple(declaration["limitations"]),
    )
