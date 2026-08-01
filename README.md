# SimContract SUMO Adapter

`simcontract-adapter-sumo` is the standalone Level-1 SUMO adapter package for
SimContract productisation. It is intentionally separate from SimContract Core
and SimContract Workbench.

## Status

This repository contains the SUMO Level-1 Alpha release candidate:

- package identity and Python metadata;
- plugin manifest for static preflight;
- adapter entry point under `simcontract.adapters`;
- capability and provenance declarations;
- evidence identity requirements;
- deterministic minimal public SUMO scenario;
- supervised SUMO process runner;
- adapter-local external execution evidence record;
- normalized trip metric extraction;
- clean rerun validation for replay limitations;
- mapping into the public Core `ExternalExecutionContribution` API;
- canonical Core ingestion and verification integration;
- scope, replay, and integration-effort records.

Replay support is limited to `RERUN_ONLY` for the bundled minimal scenario.
Validated replay is execution-scoped and must not be inferred from the static
capability declaration.

## Boundary

The dependency direction is:

```text
SimContract Workbench
    -> public SimContract plugin/application surface

simcontract-adapter-sumo
    -> public SimContract SDK/contracts
    -> SUMO process boundary

SimContract Core
    x Workbench
    x SUMO
```

This package must not vendor SimContract Core, copy research artifacts, or make
Workbench responsible for simulator authority. Level-1 includes real SUMO
execution, process and artifact provenance, normalized metrics, clean rerun
validation, and an honest `RERUN_ONLY` declaration. It excludes canonical
SimContract evidence ownership, decision replay, snapshot restore, full
continuation, city-scale transport modelling, live traffic ingestion, Workbench
orchestration, and general SUMO platform functionality.

## Local Development

Install test tools in an isolated environment, then run:

```bash
python3 -m pytest -q
```

The adapter depends on the public immutable SimContract Core alpha coordinate:

```text
simcontract-v0.4.1a1-external-evidence
```

For release-candidate validation, install in a clean virtual environment without
`PYTHONPATH` source injection:

```bash
python3 -m pip install .
python3 -m pytest -q
```

The bundled minimal scenario can be smoke-tested with:

```bash
python3 -m pytest tests/integration/test_minimal_scenario.py -q
```

## Release Boundary

This adapter does not claim decision replay, snapshot restore, full continuation,
state reconstruction, hosted security, or scientific correctness. SUMO remains
the authoritative simulator for state transitions. SimContract Core validates
adapter declarations, artifact lineage, contribution identity, and canonical
bundle integrity.
