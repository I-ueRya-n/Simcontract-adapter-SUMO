"""Bundled public scenario metadata for the SUMO Level-1 adapter."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from importlib import resources
from pathlib import Path
import shutil
from typing import Any

SCENARIO_ID = "minimal_tls_v1"
SCENARIO_VERSION = "1"
SCENARIO_PACKAGE_ROOT = "scenarios/minimal"
SCENARIO_FILES = (
    "README.md",
    "expected-output.json",
    "intervention.json",
    "minimal.edg.xml",
    "minimal.net.xml",
    "minimal.nod.xml",
    "minimal.rou.xml",
    "minimal.sumocfg",
    "provenance.json",
)


@dataclass(frozen=True)
class BundledScenario:
    """Metadata and filesystem access for a bundled public scenario."""

    scenario_id: str
    version: str
    root: Path
    files: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        data = asdict(self)
        data["root"] = str(self.root)
        data["digest"] = self.digest()
        return data

    def digest(self) -> str:
        """Return a stable digest over scenario file names and contents."""
        digest = sha256()
        for relative in sorted(self.files):
            path = self.root / relative
            digest.update(relative.encode("utf-8"))
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
        return digest.hexdigest()

    def materialize(self, destination: Path) -> Path:
        """Copy the bundled scenario into a writable execution directory."""
        destination.mkdir(parents=True, exist_ok=True)
        for relative in self.files:
            source = self.root / relative
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        return destination


def bundled_minimal_scenario() -> BundledScenario:
    """Return metadata for the bundled minimal public SUMO scenario."""
    root = resources.files("simcontract_adapter_sumo").joinpath(SCENARIO_PACKAGE_ROOT)
    return BundledScenario(
        scenario_id=SCENARIO_ID,
        version=SCENARIO_VERSION,
        root=Path(str(root)),
        files=SCENARIO_FILES,
    )

