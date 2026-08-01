"""Regression tests for the replay.validated static-vs-runtime contract fix.

Confirmed defect (pre-fix): capability_declaration() statically asserted
replay.validated: true unconditionally, even in a fresh process where no
execution or validation had ever occurred, while the adapter's own
per-execution evidence record separately asserted replay.validated: false
for every execution. The two sources contradicted each other on every call.

This file proves the corrected contract: static declarations can describe
*support* (RERUN_ONLY is implemented) but must never assert that a specific
execution was *validated*. Only an actual RerunValidationReport, produced by
validate_minimal_rerun(), can establish that.
"""
import json

from simcontract_adapter_sumo import SumoLevel1Adapter
from simcontract_adapter_sumo.capabilities import capability_declaration
from simcontract_adapter_sumo.evidence import build_external_execution_evidence
from simcontract_adapter_sumo.process import run_minimal_sumo_scenario
from simcontract_adapter_sumo.replay import replay_support_declaration, validate_minimal_rerun


class _FakeDomainManifest:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


# ---------------------------------------------------------------------------
# 1 & 2. Fresh process, no execution, validated: false; repeated calls stay false
# ---------------------------------------------------------------------------


def test_fresh_process_no_execution_reports_validated_false():
    declaration = capability_declaration()
    assert declaration["replay"]["validated"] is False
    assert declaration["replay"]["supported"] is True  # support IS honestly declared


def test_repeated_capability_calls_never_become_true_without_intervention():
    results = [capability_declaration()["replay"]["validated"] for _ in range(10)]
    assert all(r is False for r in results)


# ---------------------------------------------------------------------------
# 3. Running one scenario does not mutate the static declaration
# ---------------------------------------------------------------------------


def test_running_a_real_scenario_does_not_mutate_the_static_declaration(tmp_path):
    before = capability_declaration()["replay"]["validated"]
    assert before is False

    # Run a real scenario (requires SUMO on PATH; skip cleanly if unavailable
    # so this regression suite doesn't hard-fail in an environment without it).
    import shutil
    if shutil.which("sumo") is None:
        import pytest
        pytest.skip("SUMO binary not available on PATH in this environment")

    run_minimal_sumo_scenario(tmp_path / "run1", timeout_seconds=20)

    after = capability_declaration()["replay"]["validated"]
    assert after is False, "capability_declaration() must not become true merely because a scenario ran"


# ---------------------------------------------------------------------------
# 4. A passing rerun report remains a separate runtime artifact
# ---------------------------------------------------------------------------


def test_passing_rerun_report_is_separate_from_capability_declaration(tmp_path):
    import shutil
    if shutil.which("sumo") is None:
        import pytest
        pytest.skip("SUMO binary not available on PATH in this environment")

    report = validate_minimal_rerun(tmp_path / "rerun", timeout_seconds=20)

    assert report.ok is True
    assert report.scenario_digest_equal is True
    assert report.normalized_metrics_equal is True
    # The passing report exists as its own artifact; it must not retroactively
    # change what a fresh capability_declaration() call reports.
    assert capability_declaration()["replay"]["validated"] is False


# ---------------------------------------------------------------------------
# 5. A failing rerun does not establish validation (a REAL failure, via timeout,
#    not a mocked one)
# ---------------------------------------------------------------------------


def test_real_failing_execution_does_not_establish_validation(tmp_path):
    import shutil
    if shutil.which("sumo") is None:
        import pytest
        pytest.skip("SUMO binary not available on PATH in this environment")

    evidence = run_minimal_sumo_scenario(tmp_path / "timeout_run", timeout_seconds=0.001)
    d = evidence.to_dict()

    assert d["process"]["ok"] is False, "an unreasonably short timeout must produce a real failed execution"
    # Even given a real, failed execution record in hand, the static
    # declaration is untouched -- it takes no report as input at all.
    assert capability_declaration()["replay"]["validated"] is False


# ---------------------------------------------------------------------------
# 6. Capability declarations cannot independently establish effective replay
#    validation -- confirmed structurally: the function accepts no evidence
#    or report argument, so no runtime fact can ever reach it.
# ---------------------------------------------------------------------------


def test_capability_declaration_takes_no_runtime_evidence_argument():
    import inspect
    sig = inspect.signature(capability_declaration)
    assert list(sig.parameters) == [], (
        "capability_declaration() must remain a pure, context-free function -- "
        "if a report/evidence parameter is ever added, this test must be revisited "
        "to confirm it still cannot silently upgrade validated to True"
    )


def test_replay_support_declaration_field_set_has_no_alternate_verification_field():
    declaration = replay_support_declaration()
    allowed_keys = {
        "declared_level", "supported", "validated", "validation_scope",
        "unsupported_levels", "limitations",
    }
    assert set(declaration.keys()) == allowed_keys, (
        "no additional field (e.g. 'verified', 'confirmed') may be introduced that "
        "could be mistaken for runtime evidence"
    )


# ---------------------------------------------------------------------------
# 7. Existing capability schema / serialized shape remains compatible
# ---------------------------------------------------------------------------


def test_capability_declaration_serialized_shape_is_backward_compatible():
    declaration = capability_declaration()
    # Every field present before the fix must still be present, with the same type.
    assert isinstance(declaration["adapter_id"], str)
    assert isinstance(declaration["adapter_version"], str)
    assert isinstance(declaration["simulator"], dict)
    assert isinstance(declaration["supports"], dict)
    assert isinstance(declaration["replay"], dict)
    assert isinstance(declaration["replay"]["declared_level"], str)
    assert isinstance(declaration["replay"]["validated"], bool)  # type unchanged, value corrected
    assert isinstance(declaration["replay"]["validation_scope"], str)
    assert isinstance(declaration["replay"]["unsupported_levels"], tuple)
    assert isinstance(declaration["replay"]["limitations"], tuple)
    assert isinstance(declaration["evidence_identity_required"], tuple)
    assert isinstance(declaration["status"], (str, dict))
    # New, additive field only -- does not remove or rename anything.
    assert "supported" in declaration["replay"]


def test_capability_declaration_is_json_serializable():
    declaration = capability_declaration()
    round_tripped = json.loads(json.dumps(declaration, default=list))
    assert round_tripped["replay"]["validated"] is False
    assert round_tripped["replay"]["supported"] is True


def test_adapter_capabilities_method_reflects_the_same_fix():
    adapter = SumoLevel1Adapter(_FakeDomainManifest)
    caps = adapter.capabilities()
    assert caps["replay"]["validated"] is False
    assert caps["replay"]["supported"] is True


# ---------------------------------------------------------------------------
# 9. No unsupported Level-B / superiority claims anywhere in the repository
# ---------------------------------------------------------------------------


PROHIBITED_TERMS = ("level_b_complete", "wins", "beats", "outperforms", "outperform", "superior")


def test_repository_source_and_docs_free_of_prohibited_claims():
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[2]
    this_file = pathlib.Path(__file__).resolve()
    scan_dirs = [root / "src", root / "docs", root / "tests"]
    hits = []
    for d in scan_dirs:
        for path in d.rglob("*"):
            if not path.is_file() or path.suffix not in (".py", ".md", ".json"):
                continue
            if path.resolve() == this_file:
                continue  # this file legitimately names the prohibited terms as a deny-list
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            for term in PROHIBITED_TERMS:
                if term in text:
                    hits.append((str(path), term))
    assert hits == [], f"prohibited claim language found: {hits}"


def test_manifest_files_free_of_prohibited_claims():
    root_manifest = json.loads((__import__("pathlib").Path(__file__).resolve().parents[2] / "simcontract-plugin.json").read_text())
    dumped = json.dumps(root_manifest).lower()
    for term in PROHIBITED_TERMS:
        assert term not in dumped
