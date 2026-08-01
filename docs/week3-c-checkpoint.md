# Week 3-C Checkpoint

## Status

The SUMO adapter can run the bundled minimal scenario through a supervised
external process and emit an adapter-local external execution evidence record.

## Verification

```text
python3 -m pytest -q
18 passed in 0.61s
```

The suite includes:

- raw SUMO scenario smoke verification;
- adapter runner execution against SUMO 1.27.1;
- adapter identity, simulator version, scenario digest, command digest, process
  result, output artifact hash, and normalized metric assertions;
- missing binary dependency failure assertion.

## Sample Run

```text
Scenario ID: minimal_tls_v1
Scenario digest: 3c1abe6a7376f1dd50000b7f9aa21d1a60d1ec931c30c303fc5a1582dc9392e8
SUMO binary: Eclipse SUMO sumo 1.27.1
Sample process duration: 0.194s
Sample evidence size: 26,809 bytes
Sample record digest: 9d01360104fd203f5e649be7f126ec1debc6a68a58ef3afc4b14818144e3e2f5
Vehicle count: 2
```

The sample record digest is not a golden value because the evidence includes run
timestamps and temporary working-directory identity.

## Boundary Notes

- The evidence schema is adapter-local: `simcontract-adapter-sumo.external-execution-record.v1`.
- `canonical_simcontract_evidence` is explicitly `false`.
- Core files changed: 0.
- Workbench files changed: 0.
- Replay remains declared as `RERUN_ONLY` but not validated.
