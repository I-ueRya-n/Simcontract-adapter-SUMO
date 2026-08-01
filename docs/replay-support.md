# Replay Support

## Static Declaration vs. Runtime Validation

`capabilities()["replay"]` (`replay_support_declaration()`) is a static, honest
description of what this adapter implements. It always reports
`supported: true` (RERUN_ONLY is implemented) and always reports
`validated: false`, regardless of process history -- a static declaration has
no execution context, so it cannot certify that any specific run was ever
checked. Only a real `validate_minimal_rerun()` call, producing a
`RerunValidationReport` with its own independently computed `ok` field, is
evidence that rerun validation actually passed. Treat the two as separate
artifacts with separate provenance; do not infer runtime validation from the
static declaration alone.

## Declared Level

The Level-1 SUMO adapter declares `RERUN_ONLY` support.

This means the adapter can rerun the same scenario, configuration, and declared
intervention surface from a clean simulator start. It does not imply native
mid-run SUMO snapshot restore, decision replay, or full continuation from a
captured process state.

## Validation Scope

The W3-D validation scope is:

```text
minimal_tls_v1 clean rerun normalized-metric equivalence
```

The validation compares:

- scenario digest equality;
- process success for both runs;
- normalized metric equality;
- required output artifact names.

Raw SUMO output artifact hashes are recorded but are not required to be
byte-for-byte identical across runs.

## Unsupported Semantics

- `DECISION_REPLAY` is not supported.
- `SNAPSHOT_RESTORE` is not supported.
- `FULL_CONTINUATION` is not supported.
- Native process checkpoint restore is not claimed.
- Workbench-side traffic state reconstruction is not claimed.
