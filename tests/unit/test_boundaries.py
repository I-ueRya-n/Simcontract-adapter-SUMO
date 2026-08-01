from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _boundary_files():
    ignored_parts = {".git", ".pytest_cache", "__pycache__", "simcontract_adapter_sumo.egg-info"}
    roots = (
        ROOT / "src",
        ROOT / "docs",
        ROOT / "README.md",
        ROOT / "pyproject.toml",
        ROOT / "simcontract-plugin.json",
    )
    for root in roots:
        candidates = root.rglob("*") if root.is_dir() else (root,)
        for path in candidates:
            if not path.is_file() or any(part in ignored_parts for part in path.parts):
                continue
            yield path


def test_repo_does_not_vendor_simcontract_core_source():
    internal_core_dir = "SimContract-" + "System-Architecture-Research"
    assert not (ROOT / "src" / "simcontract").exists()
    assert not (ROOT / internal_core_dir).exists()


def test_repo_does_not_copy_paper_artifacts():
    forbidden = {
        "paper-1",
        "paper1",
        "paper_1",
        "paper-2b",
        "paper2b",
        "paper_2b",
        "artifact-v1.0.0",
    }
    names = {path.name.lower() for path in ROOT.rglob("*")}
    assert forbidden.isdisjoint(names)


def test_adapter_source_does_not_import_workbench():
    for path in _boundary_files():
        if path.suffix not in {".py", ".md", ".toml", ".json"}:
            continue
        text = path.read_text(encoding="utf-8")
        assert "simcontract_workbench" not in text
