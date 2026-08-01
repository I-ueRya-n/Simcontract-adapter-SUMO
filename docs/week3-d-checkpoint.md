# Week 3-D Checkpoint

## Status

The adapter declares and validates Level-1 `RERUN_ONLY` replay support for the
bundled minimal SUMO scenario.

## Verification

```text
python3 -m pytest -q
20 passed in 1.63s
```

The suite includes a two-run clean rerun validation using the real SUMO binary.

## Rerun Validation Result

```text
Validation scope: minimal_tls_v1 clean rerun normalized-metric equivalence
Scenario digest equal: true
Normalized metrics equal: true
Output artifact names equal: true
Raw output digests equal: false
Sample rerun validation duration: 0.660s
```

Raw SUMO artifact digests are recorded in evidence, but byte-for-byte output
identity is not required for the declared replay level.

## Unsupported Replay Semantics

- `DECISION_REPLAY` is not implemented.
- `SNAPSHOT_RESTORE` is not implemented.
- `FULL_CONTINUATION` is not implemented.
- Native SUMO process checkpoint restore is not claimed.
- Workbench-side traffic-state reconstruction is not claimed.

## Boundary Notes

- Core files changed: 0.
- Workbench files changed: 0.
- SUMO remains the authoritative simulator.
- Adapter-local evidence is still not canonical SimContract Core evidence.
