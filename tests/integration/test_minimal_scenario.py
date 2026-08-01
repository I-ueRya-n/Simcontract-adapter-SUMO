import json
import shutil
import subprocess
import xml.etree.ElementTree as ET

import pytest

from simcontract_adapter_sumo.scenarios import bundled_minimal_scenario


def test_minimal_scenario_materializes_to_writable_directory(tmp_path):
    scenario = bundled_minimal_scenario()
    target = scenario.materialize(tmp_path / "scenario")

    assert (target / "minimal.sumocfg").exists()
    assert (target / "minimal.net.xml").exists()
    assert (target / "minimal.rou.xml").exists()
    assert scenario.digest() == bundled_minimal_scenario().digest()


def test_minimal_scenario_runs_with_sumo(tmp_path):
    sumo = shutil.which("sumo")
    if sumo is None:
        pytest.skip("SUMO binary is not available on PATH")

    scenario = bundled_minimal_scenario()
    target = scenario.materialize(tmp_path / "scenario")
    output = tmp_path / "outputs"
    output.mkdir()

    result = subprocess.run(
        [
            sumo,
            "-c",
            str(target / "minimal.sumocfg"),
            "--no-step-log",
            "true",
            "--summary-output",
            str(output / "summary.xml"),
            "--tripinfo-output",
            str(output / "tripinfo.xml"),
            "--statistic-output",
            str(output / "stats.xml"),
        ],
        cwd=target,
        text=True,
        capture_output=True,
        check=False,
        timeout=20,
    )

    assert result.returncode == 0, result.stderr
    assert (output / "summary.xml").exists()
    assert (output / "tripinfo.xml").exists()
    assert (output / "stats.xml").exists()

    expected = json.loads((target / "expected-output.json").read_text(encoding="utf-8"))
    for artifact in expected["expected_artifacts"]:
        assert (output / artifact).exists()

    tripinfo = ET.parse(output / "tripinfo.xml").getroot()
    vehicle_ids = {item.attrib["id"] for item in tripinfo.findall("tripinfo")}
    assert vehicle_ids == set(expected["expected_tripinfo_vehicle_ids"])
    assert len(vehicle_ids) == expected["expected_vehicle_count"]

