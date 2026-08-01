# External Execution Evidence

The W3-C evidence record is adapter-local and pre-canonical. It is designed to
prove that a real SUMO execution can carry the identity chain needed by later
SimContract Core evidence integration.

## Included Identity Chain

- adapter ID, version, origin, and distribution;
- upstream SUMO provenance;
- SUMO executable and version;
- scenario ID, version, digest, and input artifact hashes;
- intervention identity;
- command vector and command digest;
- supervised process result;
- stdout and stderr artifact identities with bounded previews;
- output artifact identities and hashes;
- normalized trip metrics;
- replay support declaration and limitations.

## Non-Canonical Boundary

The record sets `canonical_simcontract_evidence` to `false`. It must not be used
as a replacement for a canonical SimContract evidence bundle. The purpose of this
gate is to preserve execution identity and prove the external simulator boundary
before wiring the record into core-owned evidence APIs.

## Core Contribution Mapping

The adapter now exposes a local mapping from adapter-local evidence into the
Core-owned provisional external contribution API:

```python
from simcontract_adapter_sumo import (
    artifact_sources_for_external_execution_evidence,
    build_external_execution_contribution,
)
```

The mapping is lazy and requires a Core build that provides
`simcontract.experimental.ExternalExecutionContribution`. The adapter does not
copy the Core schema and does not write canonical evidence itself.

The contribution preserves:

- adapter identity and plugin manifest identity;
- SUMO as the upstream authority source;
- scenario and configuration digests;
- output and process artifact references without absolute local paths;
- normalized scalar metrics for generic analysis;
- omitted non-scalar metric names as limitations;
- `RERUN_ONLY` replay support with explicit unsupported advanced levels.

Canonical bundle finalization remains a Core responsibility:

```text
adapter-local evidence
→ ExternalExecutionContribution
→ Core ingestion
→ canonical external bundle
→ Core verification
```

## Artifact Policy

Full stdout, stderr, summary, statistics, and tripinfo files remain external
artifacts. The evidence record stores paths relative to the run output directory,
SHA-256 hashes, sizes, and bounded previews.
