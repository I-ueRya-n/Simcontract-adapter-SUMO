# Minimal Public Scenario

The first bundled SUMO scenario is intentionally small and synthetic. It exists
to verify the external simulator boundary before any domain-specific traffic or
digital-twin data is introduced.

## Scenario Shape

| Field | Value |
| --- | --- |
| Scenario ID | `minimal_tls_v1` |
| Horizon | 60 seconds |
| Network | three-node east-west corridor |
| Traffic light | one center node |
| Vehicles | two fixed passenger vehicles |
| Routes | west-to-east and east-to-west |
| External data | none |
| GUI | not required |

## Acceptance

The scenario gate passes when a fresh copy of the bundled files can be executed
with the local SUMO binary and emits summary, statistics, and tripinfo outputs.

## Non-Goals

- no OpenStreetMap download;
- no live traffic feed;
- no random route generation;
- no graphical SUMO run;
- no claim of canonical SimContract evidence.

