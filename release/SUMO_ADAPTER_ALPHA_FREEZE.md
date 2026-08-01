# SUMO Adapter Alpha Freeze Gate

Status: PASS_LOCAL

Candidate source commit:

```text
822aa7f6e90a3f7331087f76e9c28b7b6c19fd6d
```

Future public tag:

```text
simcontract-adapter-sumo-v0.1.0a1
```

## Checklist

- [x] exact candidate commit frozen
- [x] working tree clean before release export
- [x] full suite PASS
- [x] real SUMO 1.27.1 execution PASS
- [x] public immutable Core dependency used
- [x] wheel build PASS
- [x] sdist build PASS
- [x] non-editable wheel install PASS
- [x] non-editable sdist install PASS
- [x] plugin entry-point discovery PASS
- [x] static preflight PASS
- [x] capability provenance PASS
- [x] contribution mapping PASS
- [x] Core ingestion INGESTED
- [x] Core verification VERIFIED
- [x] replay remains RERUN_ONLY
- [x] absolute executable path redacted
- [x] portable-path scan PASS
- [x] private-path/token/SSH scan PASS
- [x] SBOM/provenance generated
- [x] known limitations documented

## Local Gate Decision

```text
SUMO-ADAPTER-ALPHA-CANDIDATE: FROZEN_LOCAL
REL-SUMO-PUBLIC-CI: PENDING_PUSH
REL-SUMO-IMMUTABLE: PENDING
REL-SUMO-ANONYMOUS: BLOCKED_BY_IMMUTABLE_COORDINATE
REL-SUMO-PUBLIC: PENDING
REL-WORKBENCH-RC: PENDING_SUMO_PUBLIC
Public Alpha: NOT_YET
```
