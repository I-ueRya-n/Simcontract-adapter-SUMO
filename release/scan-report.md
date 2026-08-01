# Public History and Path Scan Report

Status: initial clean-export scan

## Source Repository Decision

The source repository history is not suitable for direct public push because
reachable historical commits contain old private or research Core coordinates.

Decision:

```text
SUMO-PUBLIC-HISTORY: CLEAN_EXPORT_REQUIRED
```

## Clean Export Decision

The clean export was created from the exact source candidate commit:

```text
822aa7f6e90a3f7331087f76e9c28b7b6c19fd6d
```

using a Git archive into a new repository root.

## Current Tree Scan

The clean export current tree was scanned for:

```text
private host paths
private Core repositories
old Core baseline commits
private SSH remotes
GitHub tokens
PyPI tokens
private key markers
```

Initial result:

```text
PASS with expected public Core HTTPS coordinate and a boundary-test string.
```

Final validation results are recorded in `release/build-test-report.md`.
