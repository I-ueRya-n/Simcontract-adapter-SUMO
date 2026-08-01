import filecmp
from pathlib import Path

from simcontract_adapter_sumo.scenarios import SCENARIO_FILES, SCENARIO_ID, bundled_minimal_scenario

ROOT = Path(__file__).resolve().parents[2]


def test_minimal_scenario_identity_and_digest_are_stable():
    scenario = bundled_minimal_scenario()

    assert scenario.scenario_id == SCENARIO_ID
    assert scenario.version == "1"
    assert set(SCENARIO_FILES) == set(scenario.files)
    assert len(scenario.digest()) == 64


def test_source_tree_and_packaged_scenario_files_match():
    packaged = bundled_minimal_scenario().root
    source_tree = ROOT / "scenarios" / "minimal"

    for relative in SCENARIO_FILES:
        assert (source_tree / relative).exists()
        assert filecmp.cmp(packaged / relative, source_tree / relative, shallow=False)

