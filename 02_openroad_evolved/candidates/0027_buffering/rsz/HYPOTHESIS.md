# Balanced geometric fanout-tree decomposition for equi-critical drivers

## Problem
Critical-sink shielding (champion 23) and the stock split-load move both assume a
driver net has a *tolerant* subset of sinks to push behind a buffer. On equi-critical
nets (ibex 943-fanout net, HA/FA sum outputs) every sink has about the same slack. There
is nothing to isolate, so the stock median split just puts half of the equally critical
sinks behind a weak buffer, and shielding skips the net. The dominant stage keeps its
huge load.

## Current heuristic
`src/move/SplitLoadGenerator.cc: SplitLoadGenerator::generate`, which feeds
`SplitLoadCandidate::applySplitBuffer`. It sorts sinks by slack, moves the
higher-slack half behind one `lowestDriveBufferCell()` placed at the driver, and only
runs for fanout > 8.

## New approach
In `SplitLoadGenerator::generate`, for every path driver with >= 6 sinks:
1. Measure the driver stage delay from the selected path (driver-pin arrival minus
   input-pin arrival) and the sink-slack spread (max - min of sink slack relative to
   the driver).
2. If spread < 0.2 * stage delay, the driver counts as **equi-critical**. In that case,
   instead of the median split, build a balanced geometric partition:
   k = ceil(sqrt(n)) clusters of equal size, using ceil(sqrt(k)) x-strips each cut by y.
   Ties are broken by pin path name.
3. `SplitLoadCandidate::applyDecompTree` gives each cluster with >= 2 sinks its own
   buffer at the cluster centroid, through `insertBufferBeforeLoads`. The buffer strength
   is then set by `resizeToTargetSlew` from the cluster net's measured load and slew.
   Singleton clusters and top-level ports stay on the driver.
4. Acceptance and rollback use the existing mechanisms: the endpoint journal and the
   champion's ratcheting-WNS and TNS guards around greedy passes. All insertions are
   journaled, and the whole tree is undone with its pass.
5. Non-equi-critical drivers with fanout > 8 keep the stock split unchanged.

Departure from the planner text: the champion policy (`src/policy/SetupLegacyPolicy.*`)
is not editable in the buffering cluster. So the tree is not a separate round-guarded
ILS move after shielding. It is a move inside the SplitLoad generator, which the stock
greedy pass and every champion recovery re-run reach. They provide the per-pass
WNS/TNS acceptance.

## Why WNS/TNS should improve
The driver load drops from n sink pins (plus a Steiner tree spanning all of them) to
about sqrt(n) buffer inputs with short wires. That shortens the dominant stage on the
worst paths. Each cluster buffer drives only about sqrt(n) local pins, so the added stage
is short. The lightly loaded driver also gains more from later upsizing.

## What to look for in the path report
`decomp*` buffers right after the former high-fanout driver on the worst paths. The
driver stage's fanout should fall from hundreds to about sqrt(n), with smaller driver
delay and slew. Expect a small extra buffer stage delay.

## Risks
- On low-fanout HA/FA nets (6-12 sinks), the extra buffer stage can cost more than the
  load reduction saves. The endpoint journal and the champion WNS guard reject it.
- Centroid placement can displace neighbours during legalization.
- The decomposition replaces the stock split on equi-critical nets. Where the split
  would have helped, it is no longer tried for that driver in that pass.
- `decomp_*_applied` counts trees whose buffers still exist when the generator is
  destroyed. If a later round journal removes them after a generator rebuild, the count
  can be overstated.

## Files changed
- `src/move/SplitLoadGenerator.cc`: equi-critical detection, balanced sqrt(n) geometric
  clustering, decomposition candidate, and RSZ_EVOLVE counters (reported in the destructor).
- `src/move/SplitLoadGenerator.hh`: destructor, stats member, class comment.
- `src/move/SplitLoadCandidate.cc`: new constructor and `applyDecompTree()` (one
  journaled buffer per cluster, slew-based sizing).
- `src/move/SplitLoadCandidate.hh`: `FanoutDecompStats`, new constructor and members.

Counters: `decomp_drivers_examined`, `decomp_equicritical`, `decomp_trees_committed`,
`decomp_buffers_inserted`, `decomp_trees_applied`, `decomp_buffers_applied`.
