# Public Provenance

Status: local release-candidate provenance

## Source

The public release candidate was produced from:

```text
source repository: internal-sumo-adapter-source
source commit: 822aa7f6e90a3f7331087f76e9c28b7b6c19fd6d
export method: git archive of the exact source commit into a new public-root repository
```

The source repository history contains old private Core dependency coordinates,
so the public adapter must use this clean export instead of pushing the source
repository ancestry.

## Core Coordinate

```text
repository: https://github.com/I-ueRya-n/SimContract-Core.git
tag: simcontract-v0.4.1a1-external-evidence
commit: c2993f737057a471785162a3bdf5ff986ee07db6
package version: 0.4.1a1
```

## Candidate Tag

The future public immutable adapter tag should be:

```text
simcontract-adapter-sumo-v0.1.0a1
```

The tag should point to the final clean public release-candidate commit, not to
the internal source commit.
