# Critical-sink load shielding as a third ILS move

## Problem
JPEG/AES WNS is limited by FA/HA/XOR stages with fanout 7-34 that sizing cannot speed up.
The champion recovery and slack reclamation can only downsize side loads; the tolerant
sinks still load the critical stage's output net.

## Current heuristic
`src/policy/SetupLegacyPolicy.cc: runTnsRecovery` (greedy bottleneck recovery + `reclaimSlack`).
Stock `SplitLoadGenerator` only fires for fanout > 8, uses the lowest-drive buffer and a fixed
median split.

## New approach
After the champion recovery and reclaim cycles, `shieldTolerantLoads`:
1. Rank non-sequential path drivers (after launch CK->Q) of up to 300 violating endpoints by
   violating-slack weight; take the top 40.
2. Per driver net, measure each sink's slack; tolerant sinks have (slack - worst) >= 0.3 *
   (best - worst) of that net; needs >=3 sinks, >=1 critical and >=1 tolerant.
3. Tolerant sinks are moved behind one new buffer placed at their centroid. Three strengths
   (quartiles of the drive-resistance-sorted buffer list) are each tried on a journal
   checkpoint with real STA and restored; the best passing one (highest TNS) is re-applied
   and committed.
4. Acceptance: WNS >= ratcheting floor (champion post-stock WNS, raised on each commit), every
   one of the 64 worst endpoints keeps its pre-shield slack, and TNS improves by >= 0.5 ps.
5. If anything committed, the unchanged greedy recovery re-runs with the ratcheted floor.

## Why WNS/TNS should improve
Lower load and output slew on the non-upsizable stage shorten the critical arcs directly;
tolerant sinks absorb the buffer delay from slack they already have.

## Path report
Critical FA/HA/XOR stage: lower fanout and slew on its output; `shield*` buffers feeding
the formerly side sinks.

## Risks
Buffer input cap or legalization displacement may cancel the gain on short nets (such trials
are rejected by real STA); runtime from up to 120 measured alternatives + 4 evals/driver.

## Files changed
- src/policy/SetupLegacyPolicy.cc: `shieldTolerantLoads`, call site after reclaim, RSZ_EVOLVE counters.
- src/policy/SetupLegacyPolicy.hh: `ShieldStats` and method declaration.
