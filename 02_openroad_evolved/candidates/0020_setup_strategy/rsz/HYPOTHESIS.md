# Iterated local search: greedy TNS recovery + batch slack reclamation

## Problem
Champion bottleneck TNS recovery (`SetupLegacyPolicy::runTnsRecovery`) stops at a local
optimum: it only strengthens critical drivers. Immovable stages (FA/HA chains, shared cones)
stay slow because positive-slack side loads (often upsized by earlier repair) load their nets.

## Current heuristic
`src/policy/SetupLegacyPolicy.cc: runTnsRecovery` - ranked-driver, single-move trials with a
WNS floor and TNS-gain acceptance, run once after the stock loop.

## New approach
After the unchanged first greedy pass (`run_greedy`), up to 2 cycles of:
1. `collectReclaimCandidates`: expand worst paths of up to 600 violating endpoints, take loads
   (input pins not on the path) of path-driver nets, whose cell has positive output slack
   greater than 2x predicted downsize penalty (dR * Cload) and a bounded slew increase vs the
   liberty max-transition. Next smaller input-cap equivalent cell is chosen. Ranked by
   path-slack weight x driver resistance x input-cap reduction.
2. `reclaimSlack`/`tryReclaimGroup`: journaled batches of 16 downsizes, measured with real
   timing; accepted only if WNS >= ratcheted floor (starts at champion post-stock WNS) and TNS
   improves; otherwise journal restored and the group bisected (bounded eval budget).
3. Unchanged greedy re-run on the lighter loads with the ratcheted floor.

## Why WNS/TNS should improve
Lower load capacitance on critical nets cuts driver delay/slew of unmovable stages; the
freed delay is recovered at the cost of non-critical slack. Floored => monotone vs champion.

## Path report
Fewer/smaller fan-out loads at chain stage outputs; critical-stage delay decreasing; side-load
cells smaller with slack still >= 0.

## Risks
Slew increase on downsized cells (guarded by slew-fraction filter); runtime (bounded by 160
batch evals per cycle); DRV not directly counted - rely on slew guard.

## Files changed
- src/policy/SetupLegacyPolicy.cc: greedy wrapped in lambda, reclaim step, counters.
- src/policy/SetupLegacyPolicy.hh: reclaim structs/method declarations.
