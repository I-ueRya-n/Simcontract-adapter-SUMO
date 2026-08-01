# Week 3-B Checkpoint

## Status

The standalone SUMO Level-1 adapter package and deterministic public scenario
are implemented.

## Scenario

```text
Scenario ID: minimal_tls_v1
Scenario digest: 3c1abe6a7376f1dd50000b7f9aa21d1a60d1ec931c30c303fc5a1582dc9392e8
SUMO binary: Eclipse SUMO sumo 1.27.1
Horizon: 60 seconds
Vehicles: 2
Expected artifacts: summary.xml, stats.xml, tripinfo.xml
```

## Verification

```text
python3 -m pytest -q
14 passed in 0.28s
```

The suite includes a real SUMO smoke run that materializes the bundled scenario
into a writable temporary directory and verifies the expected output artifacts
and tripinfo vehicle identities.

## Integration-Effort Snapshot

```text
Adapter production LOC: 247
Test LOC: 174
Scenario files: 9
Core files changed: 0
Workbench files changed: 0
```

## Boundary Notes

- SimContract Core source is not copied into this repository.
- Workbench source is not imported by the adapter package.
- SUMO remains the upstream simulator authority.
- Canonical evidence emission is not implemented in this gate.
- Replay support remains declared but not validated.
