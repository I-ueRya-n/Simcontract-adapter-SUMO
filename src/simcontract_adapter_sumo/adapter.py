"""Adapter entry point for the standalone SUMO Level-1 package."""
from __future__ import annotations

from typing import Any, Callable

from ._metadata import ADAPTER_ID, ADAPTER_VERSION, CONTRACT_VERSION
from .capabilities import capability_declaration
from .provenance import upstream_sumo_provenance
from .scenarios import SCENARIO_ID


class SumoLevel1Adapter:
    """Thin adapter facade backed by public SimContract manifest APIs."""

    domain_id = ADAPTER_ID
    contract_version = CONTRACT_VERSION
    roles: tuple[Any, ...] = ()

    def __init__(self, domain_manifest_type: Callable[..., Any]) -> None:
        self._domain_manifest_type = domain_manifest_type

    @property
    def manifest(self) -> Any:
        """Return the core-owned domain manifest object."""
        return self._domain_manifest_type(
            domain_id=ADAPTER_ID,
            domain_version=ADAPTER_VERSION,
            contract_version=CONTRACT_VERSION,
            origin="third_party_open_source",
            roles=(),
            stage_order=(0,),
            scenario_ids=(SCENARIO_ID,),
        )

    def capabilities(self) -> dict[str, Any]:
        """Return the adapter capability declaration."""
        return capability_declaration()

    def upstream_provenance(self) -> dict[str, Any]:
        """Return static upstream SUMO project provenance."""
        return upstream_sumo_provenance()


def make_adapter() -> SumoLevel1Adapter:
    """Create the adapter through the public SimContract contract surface."""
    try:
        from simcontract.contracts import DomainManifest
    except Exception as exc:  # pragma: no cover - depends on local core install
        raise RuntimeError(
            "simcontract core v0.4.0 baseline is required to instantiate the SUMO adapter"
        ) from exc
    return SumoLevel1Adapter(DomainManifest)

