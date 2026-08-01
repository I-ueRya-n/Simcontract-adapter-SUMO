# Known Limitations

The SUMO Level-1 adapter currently supports a deterministic minimal public SUMO
scenario and real external process execution.

It does not claim:

- decision replay;
- validated replay from the static capability declaration;
- snapshot restore;
- full continuation;
- state reconstruction;
- hosted security;
- production high concurrency;
- scientific correctness;
- general SUMO model validity.

The declared replay level is:

```text
RERUN_ONLY
```

Core verification confirms contribution identity, artifact lineage, and bundle
integrity. It does not validate SUMO physics or scientific conclusions.
