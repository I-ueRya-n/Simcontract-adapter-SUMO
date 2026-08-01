# Build and Test Report

Status: PASS_LOCAL

## Test Suite

```text
python3 -m pytest -q
35 passed, 2 skipped
```

## Build

```text
python3 -m build
wheel: PASS
sdist: PASS
```

Artifact hashes:

```text
6cd703456ffce72cb6481f4955b6807f296692600353ec2995af6c3c6c833a28  dist/simcontract_adapter_sumo-0.1.0a1-py3-none-any.whl
9af2227fbd8e84faa4f1b60bb6e6d6b00015a9b34287c0f4e22fac6adf4abb39  dist/simcontract_adapter_sumo-0.1.0a1.tar.gz
```

## Clean Installation

Wheel install:

```text
simcontract: 0.4.1a1
simcontract-adapter-sumo: 0.1.0a1
Core source: public HTTPS tag simcontract-v0.4.1a1-external-evidence
Core import: site-packages
Adapter import: site-packages
```

Sdist install:

```text
simcontract: 0.4.1a1
simcontract-adapter-sumo: 0.1.0a1
Core source: public HTTPS tag simcontract-v0.4.1a1-external-evidence
Core import: site-packages
Adapter import: site-packages
```

## Plugin Checks

```text
entry-point discovery: PASS
static preflight: PASS
capability provenance: PASS
implementation commit: 822aa7f6e90a3f7331087f76e9c28b7b6c19fd6d
expected implementation commit: 822aa7f6e90a3f7331087f76e9c28b7b6c19fd6d
replay level: RERUN_ONLY
static replay.validated: false
```

## Real SUMO and Core Roundtrip

```text
adapter_execution_status: COMPLETED
validation_status: ACCEPTED
ingestion_status: INGESTED
verification_status: VERIFIED
bundle_id: external-bundle:539a84ea95d2e0fe0c7f5e6440ca9c2bc5b14560ffa428606802fd7cac18fb18
content_digest: 539a84ea95d2e0fe0c7f5e6440ca9c2bc5b14560ffa428606802fd7cac18fb18
contribution_id: sumo-external-contribution:147084088f0808b7dbdaf020931a20babab2ad8ee28e7aca4a6dbf166d9f9cc5
external_execution_id: sumo-execution:59da4579537908fba88305aa21509536fe14e67bb0d78cf9384a4b3949dd46a9
artifact_count: 14
metric_count: 5
simulator: Eclipse SUMO sumo 1.27.1
simulator executable in evidence: sumo
```

## Negative Checks

```text
tampered canonical artifact rejection: ARTIFACT_HASH_MISMATCH
implementation identity mismatch rejection: IMPLEMENTATION_IDENTITY_MISMATCH
absolute local artifact path rejection: covered by public Core regression
host executable path redaction: covered by adapter regression and real roundtrip assertion
```

## Hygiene

```text
compileall: PASS
JSON/YAML parsing: PASS
private-path/token/SSH scan: PASS except expected public Core HTTPS coordinate
portable canonical bundle scan: PASS
pip-audit after proof environment setuptools hardening: PASS for PyPI-auditable dependencies
```

`simcontract`, `simcontract-adapter-sumo`, and `simcontract-workbench` are not on
PyPI at this Alpha gate, so `pip-audit` reports them as not auditable by PyPI
name. `pip`, `PyYAML`, and upgraded proof-environment `setuptools` reported no
known vulnerabilities.
