"""Capability declaration for the SUMO Level-1 adapter scaffold."""
from __future__ import annotations

from typing import Any

from ._metadata import ADAPTER_ID, ADAPTER_VERSION, SIMULATOR_NAME
from .contribution import CONTRIBUTION_MAPPING_STATUS
from .evidence import required_evidence_identity_fields
from .replay import replay_support_declaration


def capability_declaration() -> dict[str, Any]:
    """Return an explicit, non-authoritative capability declaration."""
    return {
        "adapter_id": ADAPTER_ID,
        "adapter_version": ADAPTER_VERSION,
        "simulator": {
            "name": SIMULATOR_NAME,
            "authority": "upstream_simulator",
        },
        "supports": {
            "static_manifest": True,
            "factory_entry_point": True,
            "deterministic_public_scenario": True,
            "process_execution": True,
            "intervention_mapping": False,
            "metric_extraction": True,
            "adapter_local_evidence_emission": True,
            "core_external_contribution_mapping": True,
            "canonical_evidence_emission": False,
            "timeout_control": True,
            "error_taxonomy": True,
        },
        # This is a static, context-free declaration -- no execution has
        # necessarily happened when this function is called. It must never
        # assert validated=True; only an actual runtime rerun-validation
        # result (validate_minimal_rerun()) can establish that. See
        # replay.replay_support_declaration()'s docstring.
        "replay": replay_support_declaration(validated=False),
        "evidence_identity_required": required_evidence_identity_fields(),
        "status": CONTRIBUTION_MAPPING_STATUS,
    }
