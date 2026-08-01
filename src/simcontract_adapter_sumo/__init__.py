"""Standalone SUMO Level-1 adapter for SimContract."""
from __future__ import annotations

from ._metadata import ADAPTER_ID, ADAPTER_VERSION
from .adapter import SumoLevel1Adapter, make_adapter
from .contribution import (
    CoreExternalEvidenceApiUnavailable,
    artifact_sources_for_external_execution_evidence,
    build_external_execution_contribution,
    map_external_execution_evidence_to_contribution,
)
from .process import run_minimal_sumo_scenario
from .replay import validate_minimal_rerun

__all__ = [
    "ADAPTER_ID",
    "ADAPTER_VERSION",
    "CoreExternalEvidenceApiUnavailable",
    "SumoLevel1Adapter",
    "artifact_sources_for_external_execution_evidence",
    "build_external_execution_contribution",
    "make_adapter",
    "map_external_execution_evidence_to_contribution",
    "run_minimal_sumo_scenario",
    "validate_minimal_rerun",
]

__version__ = "0.1.0a1"
