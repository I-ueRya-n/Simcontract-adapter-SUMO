# Security and Evidence Boundary

## Supported Release Candidate

This repository is prepared as the SUMO Level-1 Alpha release candidate for
SimContract public release engineering.

## Boundary

The adapter records process execution, artifact hashes, command digests,
normalized metrics, and replay declarations. It does not validate SUMO physics,
scientific correctness, hosted security controls, or arbitrary simulator state
reconstruction.

Portable evidence must not contain private host paths, private Git coordinates,
tokens, credentials, or SSH remotes. Local operational logs may contain local
runtime paths when they are not release-facing evidence.

## Replay Claims

The adapter declares:

```text
Replay level: RERUN_ONLY
Validated replay: NOT_CLAIMED_BY_STATIC_DECLARATION
Decision replay: NOT_CLAIMED
Snapshot restore: NOT_CLAIMED
State reconstruction: NOT_CLAIMED
Full continuation: NOT_CLAIMED
```

## Reporting

For private security reports, contact the maintainer directly. Do not publish
credentials, private paths, or unreleased evidence bundles in public issues.
