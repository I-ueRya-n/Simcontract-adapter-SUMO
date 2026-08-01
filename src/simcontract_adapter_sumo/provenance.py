"""Static upstream provenance for the SUMO adapter scaffold."""
from __future__ import annotations

from typing import Any

from ._metadata import SIMULATOR_LICENSE, SIMULATOR_NAME, SIMULATOR_PROJECT_URL


def upstream_sumo_provenance() -> dict[str, Any]:
    """Return upstream SUMO project provenance known before execution."""
    return {
        "project_name": SIMULATOR_NAME,
        "repository_url": SIMULATOR_PROJECT_URL,
        "release": None,
        "commit_hash": None,
        "license_id": SIMULATOR_LICENSE,
        "citation": None,
        "integration_mode": "external_process",
        "source_modified": False,
        "modification_summary": None,
    }

