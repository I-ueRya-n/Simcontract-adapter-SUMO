# Integration Effort Ledger

This ledger is updated at each Week 3 gate. Values are measured from the
standalone adapter repository unless noted otherwise.

| Measure | Value |
| --- | ---: |
| Adapter production LOC | 686 |
| Test LOC | 266 |
| Scenario files | 9 |
| Manifest/config files | 3 |
| Core files changed | 0 |
| Workbench files changed | 0 |
| Public APIs used | `simcontract.contracts.DomainManifest` |
| SUMO-specific dependencies | adapter repo only |
| Setup commands | `python3 -m pytest -q` |
| Runtime | full suite 1.63s; sample rerun validation 0.660s |
| Evidence size | sample adapter-local JSON 26,809 bytes |
| Scenario digest | `3c1abe6a7376f1dd50000b7f9aa21d1a60d1ec931c30c303fc5a1582dc9392e8` |
| Known unsupported capabilities | intervention mapping, canonical core evidence, snapshot restore, full continuation |
