from simcontract_adapter_sumo.artifacts import command_digest, stable_json_digest
from simcontract_adapter_sumo.process import (
    COMPLETED,
    MISSING_OUTPUT,
    NONZERO_EXIT,
    _classify_return,
    _portable_executable_identity,
    _sumo_output_argument,
    execution_support_status,
)


def test_process_execution_is_enabled_for_w3_c():
    status = execution_support_status()

    assert status.implemented is True
    assert status.gate == "W3-C"
    assert "emit adapter-local evidence" in status.reason


def test_command_digest_is_stable_for_exact_command_vector():
    command = ["sumo", "-c", "minimal.sumocfg"]

    assert command_digest(command) == command_digest(tuple(command))
    assert command_digest(command) != command_digest(["sumo", "-c", "other.sumocfg"])


def test_stable_json_digest_ignores_key_order():
    assert stable_json_digest({"a": 1, "b": 2}) == stable_json_digest({"b": 2, "a": 1})


def test_sumo_output_argument_is_relative_to_process_cwd(tmp_path):
    scenario_dir = tmp_path / "scenario"
    artifacts_dir = tmp_path / "artifacts"
    target = artifacts_dir / "summary.xml"

    assert _sumo_output_argument(target, cwd=scenario_dir) == "../artifacts/summary.xml"


def test_executable_identity_omits_host_absolute_path():
    assert _portable_executable_identity("/home/user/.local/bin/sumo") == "sumo"
    assert _portable_executable_identity("sumo") == "sumo"


def test_process_failure_classification(tmp_path):
    missing = tmp_path / "missing.xml"
    ok, reason, timeout_kind = _classify_return(0, [missing])
    assert ok is False
    assert reason == MISSING_OUTPUT
    assert timeout_kind == MISSING_OUTPUT

    ok, reason, timeout_kind = _classify_return(2, [])
    assert ok is False
    assert reason == NONZERO_EXIT
    assert timeout_kind == NONZERO_EXIT

    ok, reason, timeout_kind = _classify_return(0, [])
    assert ok is True
    assert reason == COMPLETED
    assert timeout_kind is None
