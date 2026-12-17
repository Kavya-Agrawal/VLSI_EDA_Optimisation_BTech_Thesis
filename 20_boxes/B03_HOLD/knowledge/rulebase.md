# Rulebase — B03_HOLD (self-evolving)

Rules marked [fixed] are safety constraints and cannot be removed by agents.

## Safety [fixed]
- Edit only `src/RepairHold.cc` and `src/RepairHold.hh`. Other edits are reverted automatically.
- Hold fixes may only insert delay buffers / resize cells: the netlist function must stay identical.
- Every hold violation the stock algorithm fixes must still be fixed (gate). Never trade residual hold slack for score.
- Placement must stay legalizable; no new DRV; deterministic decisions (no wall-clock, no unseeded randomness).

## Method
- The lever is *cost*: setup slack consumed by hold buffers, number/size of hold buffers, where they are placed.
- Think about the shared fan-in/fan-out: one buffer at a shared point can fix several endpoints at once.
- Respect what setup repair just did (it ran immediately before): do not undo its gains.
