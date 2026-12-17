# Rulebase — B02_TARGETS (self-evolving)

Rules marked [fixed] are safety constraints and cannot be removed by agents.

## Safety [fixed]
- Edit only `src/RepairTargetCollector.cc` and `src/RepairTargetCollector.hh`. Other edits are reverted automatically.
- Keep every public method's signature and meaning; the frozen policies call them.
- Deterministic results: stable ordering with explicit tie-breaks; serial and parallel scans must agree; no
  wall-clock or unseeded randomness.
- The objective is WNS (first) and TNS after the CTS-stage setup repair; not runtime.

## Method
- Change what is selected or in which order (endpoints, paths, driver pins, effort per endpoint), and say why the
  move generators will then buy more slack.
- Use measurable netlist/timing quantities only (slack, delay shares, fanout, path sharing); never names.
