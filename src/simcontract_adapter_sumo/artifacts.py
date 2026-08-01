"""Artifact identity helpers for SUMO adapter execution records."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
import json
from typing import Any, Sequence


@dataclass(frozen=True)
class ArtifactRecord:
    """Bounded identity record for an external artifact."""

    path: str
    sha256: str
    size_bytes: int
    preview: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)


def stable_json_digest(data: Any) -> str:
    """Return a stable SHA-256 digest for JSON-compatible data."""
    payload = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256(payload).hexdigest()


def command_digest(command: Sequence[str]) -> str:
    """Return a digest for an exact command vector."""
    return stable_json_digest(list(command))


def file_sha256(path: Path) -> str:
    """Return a SHA-256 digest for a file."""
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact_record(path: Path, base_dir: Path, preview_bytes: int = 2048) -> ArtifactRecord:
    """Return a bounded artifact identity record with a small text preview."""
    try:
        display_path = str(path.relative_to(base_dir))
    except ValueError:
        display_path = str(path)
    raw = path.read_bytes()
    preview = raw[:preview_bytes].decode("utf-8", errors="replace")
    return ArtifactRecord(
        path=display_path,
        sha256=file_sha256(path),
        size_bytes=path.stat().st_size,
        preview=preview,
    )
