# SUMO Adapter Scope

## Purpose

The Level-1 SUMO adapter demonstrates that an external simulator can attach to
SimContract without modifying SimContract Core and without placing simulator
logic inside Workbench.

## Included In Level-1

- standalone package;
- public synthetic scenario;
- real SUMO execution;
- process and artifact provenance;
- command digest and bounded log preview;
- normalized metrics;
- clean rerun validation;
- `RERUN_ONLY` capability declaration.

## Excluded From Level-1

- canonical SimContract evidence ownership;
- decision replay;
- snapshot restore;
- full continuation;
- city-scale transport modelling;
- live traffic ingestion;
- Workbench orchestration;
- general SUMO platform functionality.

## Authority Boundary

SUMO remains authoritative for traffic-state transitions. The adapter may
translate configuration, supervise the process, capture provenance, and extract
normalized metrics, but it must not replace SUMO's native model or make
Workbench a traffic simulator.

## Evidence Boundary

The adapter currently emits adapter-local external execution evidence. That
record is not canonical SimContract Core evidence. Canonical external evidence
ingestion must be defined through a core-owned RFC before stable API claims are
made.
