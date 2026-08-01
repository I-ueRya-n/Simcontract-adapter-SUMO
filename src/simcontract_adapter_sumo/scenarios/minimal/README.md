# Minimal TLS Scenario

This is a synthetic public SUMO scenario for the Level-1 adapter gate.

The scenario has:

- three nodes in a short east-west corridor;
- one traffic-light node at the center;
- two fixed routes;
- two deterministic vehicles;
- a 60-second fixed horizon;
- no external data downloads;
- no GUI requirement.

The bundled `intervention.json` records the intended controlled intervention
surface for later adapter execution work. This commit only validates that SUMO
can run the fixed scenario and produce outputs.

