"""Supervised external process execution for SUMO scenarios."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time
from typing import Any, Sequence

from ._metadata import SIMULATOR_NAME
from .artifacts import artifact_record, command_digest
from .errors import ExecutionDependencyError
from .evidence import ExternalExecutionEvidence, build_external_execution_evidence
from .metrics import parse_tripinfo_metrics
from .scenarios import BundledScenario, bundled_minimal_scenario

STARTUP_TIMEOUT = "STARTUP_TIMEOUT"
EXECUTION_TIMEOUT = "EXECUTION_TIMEOUT"
SHUTDOWN_TIMEOUT = "SHUTDOWN_TIMEOUT"
PROCESS_CRASH = "PROCESS_CRASH"
NONZERO_EXIT = "NONZERO_EXIT"
MISSING_OUTPUT = "MISSING_OUTPUT"
PROTOCOL_FAILURE = "PROTOCOL_FAILURE"
COMPLETED = "COMPLETED"


@dataclass(frozen=True)
class ExecutionSupportStatus:
    """Process-execution readiness reported by the adapter."""

    implemented: bool
    gate: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)


@dataclass(frozen=True)
class ProcessExecutionResult:
    """Structured result for a supervised SUMO process."""

    ok: bool
    command: tuple[str, ...]
    command_digest: str
    working_directory_policy: str
    working_directory: str
    started_at_utc: str
    ended_at_utc: str
    duration_seconds: float
    exit_code: int | None
    termination_reason: str
    timeout_kind: str | None
    stdout_artifact: dict[str, Any]
    stderr_artifact: dict[str, Any]
    produced_artifacts: dict[str, Any]
    simulator_version: str
    environment_identity: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)


def execution_support_status() -> ExecutionSupportStatus:
    """Return the current process execution support status."""
    return ExecutionSupportStatus(
        implemented=True,
        gate="W3-C",
        reason="The adapter can run the bundled minimal SUMO scenario and emit adapter-local evidence.",
    )


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _environment_identity() -> dict[str, Any]:
    return {
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
    }


def _decode_stream(value: str | bytes | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def _simulator_version(sumo_binary: str) -> str:
    result = subprocess.run(
        [sumo_binary, "--version"],
        text=True,
        capture_output=True,
        check=False,
        timeout=5,
    )
    first_line = (result.stdout or result.stderr).splitlines()[0]
    return first_line.strip()


def _artifact_map(paths: Sequence[Path], base_dir: Path) -> dict[str, Any]:
    return {path.name: artifact_record(path, base_dir).to_dict() for path in paths if path.exists()}


def _input_artifacts(scenario: BundledScenario) -> dict[str, Any]:
    paths = [scenario.root / relative for relative in scenario.files]
    return _artifact_map(paths, scenario.root)


def _write_streams(artifacts_dir: Path, stdout: str, stderr: str) -> tuple[Path, Path]:
    stdout_path = artifacts_dir / "sumo.stdout.txt"
    stderr_path = artifacts_dir / "sumo.stderr.txt"
    stdout_path.write_text(stdout, encoding="utf-8")
    stderr_path.write_text(stderr, encoding="utf-8")
    return stdout_path, stderr_path


def _classify_return(exit_code: int, expected_outputs: Sequence[Path]) -> tuple[bool, str, str | None]:
    if exit_code < 0:
        return False, PROCESS_CRASH, PROCESS_CRASH
    if exit_code != 0:
        return False, NONZERO_EXIT, NONZERO_EXIT
    if any(not path.exists() for path in expected_outputs):
        return False, MISSING_OUTPUT, MISSING_OUTPUT
    return True, COMPLETED, None


def _sumo_output_argument(path: Path, *, cwd: Path) -> str:
    """Return a SUMO command path relative to the process working directory."""
    return os.path.relpath(path, cwd).replace(os.sep, "/")


def _portable_executable_identity(binary: str) -> str:
    """Return a path-neutral executable identity for evidence records."""
    name = Path(binary).name
    return name or binary


def run_minimal_sumo_scenario(
    output_dir: Path,
    *,
    timeout_seconds: float = 20,
    sumo_binary: str | None = None,
) -> ExternalExecutionEvidence:
    """Run the bundled minimal SUMO scenario and return adapter-local evidence."""
    binary = sumo_binary or shutil.which("sumo")
    if binary is None:
        raise ExecutionDependencyError("SUMO binary is not available on PATH")
    binary_path = Path(binary)
    if binary_path.is_absolute():
        if not binary_path.exists():
            raise ExecutionDependencyError(f"SUMO binary does not exist: {binary}")
    else:
        resolved = shutil.which(binary)
        if resolved is None:
            raise ExecutionDependencyError(f"SUMO binary is not available on PATH: {binary}")
        binary = resolved
    evidence_binary = _portable_executable_identity(binary)

    output_dir.mkdir(parents=True, exist_ok=True)
    scenario = bundled_minimal_scenario()
    scenario_dir = scenario.materialize(output_dir / "scenario")
    artifacts_dir = output_dir / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    summary_path = artifacts_dir / "summary.xml"
    stats_path = artifacts_dir / "stats.xml"
    tripinfo_path = artifacts_dir / "tripinfo.xml"
    expected_outputs = (summary_path, stats_path, tripinfo_path)
    execution_command = (
        binary,
        "-c",
        "minimal.sumocfg",
        "--no-step-log",
        "true",
        "--summary-output",
        _sumo_output_argument(summary_path, cwd=scenario_dir),
        "--tripinfo-output",
        _sumo_output_argument(tripinfo_path, cwd=scenario_dir),
        "--statistic-output",
        _sumo_output_argument(stats_path, cwd=scenario_dir),
    )
    evidence_command = (evidence_binary, *execution_command[1:])

    started_at = _utc_now()
    start_monotonic = time.monotonic()
    stdout = ""
    stderr = ""
    exit_code: int | None = None
    timeout_kind: str | None = None
    termination_reason = COMPLETED
    try:
        completed = subprocess.run(
            list(execution_command),
            cwd=scenario_dir,
            text=True,
            capture_output=True,
            check=False,
            timeout=timeout_seconds,
        )
        stdout = completed.stdout
        stderr = completed.stderr
        exit_code = completed.returncode
        ok, termination_reason, timeout_kind = _classify_return(exit_code, expected_outputs)
    except subprocess.TimeoutExpired as exc:
        stdout = _decode_stream(exc.stdout)
        stderr = _decode_stream(exc.stderr)
        ok = False
        termination_reason = EXECUTION_TIMEOUT
        timeout_kind = EXECUTION_TIMEOUT
    ended_at = _utc_now()
    duration = time.monotonic() - start_monotonic

    stdout_path, stderr_path = _write_streams(artifacts_dir, stdout, stderr)
    produced_artifacts = _artifact_map(expected_outputs, output_dir)
    stdout_artifact = artifact_record(stdout_path, output_dir).to_dict()
    stderr_artifact = artifact_record(stderr_path, output_dir).to_dict()

    metrics: dict[str, Any] = {}
    if ok:
        try:
            metrics = parse_tripinfo_metrics(tripinfo_path)
        except Exception as exc:  # noqa: BLE001 - parser failures become protocol failures
            ok = False
            termination_reason = PROTOCOL_FAILURE
            timeout_kind = PROTOCOL_FAILURE
            stderr_path.write_text(
                stderr + f"\nmetric extraction failed: {type(exc).__name__}: {exc}\n",
                encoding="utf-8",
            )
            stderr_artifact = artifact_record(stderr_path, output_dir).to_dict()

    simulator_version = _simulator_version(binary)
    process_result = ProcessExecutionResult(
        ok=ok,
        command=evidence_command,
        command_digest=command_digest(evidence_command),
        working_directory_policy="temporary_materialized_scenario_copy",
        working_directory=str(scenario_dir),
        started_at_utc=started_at,
        ended_at_utc=ended_at,
        duration_seconds=duration,
        exit_code=exit_code,
        termination_reason=termination_reason,
        timeout_kind=timeout_kind,
        stdout_artifact=stdout_artifact,
        stderr_artifact=stderr_artifact,
        produced_artifacts=produced_artifacts,
        simulator_version=simulator_version,
        environment_identity=_environment_identity(),
    )
    artifacts = {
        "input_artifacts": _input_artifacts(scenario),
        "output_artifacts": produced_artifacts,
    }
    return build_external_execution_evidence(
        invocation={
            "invocation_authority": "simcontract-adapter-sumo",
            "invocation_mode": "direct_python_api",
        },
        simulator={
            "name": SIMULATOR_NAME,
            "executable": evidence_binary,
            "version": simulator_version,
        },
        scenario_id=scenario.scenario_id,
        scenario_version=scenario.version,
        scenario_digest=scenario.digest(),
        scenario_root=scenario_dir,
        process=process_result.to_dict(),
        output_artifacts=artifacts,
        normalized_metrics=metrics,
    )
