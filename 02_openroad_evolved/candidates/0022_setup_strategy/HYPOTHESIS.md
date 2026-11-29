# Adaptive group-testing acceptance with critical-set guard for slack-reclaim batches

## Problem
Whole-batch accept/reject of the 16-move reclaim batches (post-recovery ILS) discards most
batches and only checks design WNS, so a hidden harmful move can erode a near-critical
endpoint (JPEG WNS loss) while a beneficial subset in a rejected batch is lost.

## Current heuristic
`src/policy/SetupLegacyPolicy.cc: tryReclaimGroup` - accept iff WNS >= ratcheted floor and
TNS improves; otherwise bisect (no per-endpoint check, no memory of culprits).

## New approach
- Before each group test, snapshot the critical set (violating endpoints or within 3 ps of
  the WNS / floor).
- Accept only if WNS >= floor, TNS improves AND no critical endpoint falls below
  max(own snapshot, floor) - 0.2 ps (Pareto guard). Otherwise restore the identical
  journal checkpoint and bisect recursively down to single moves; accepted sub-groups are
  committed (moves recovered from rejected batches).
- Singleton culprits are tabu'd and skipped in later cycles/batches (eval budget 160->200).

## Why WNS/TNS should improve
Per-endpoint guard isolates WNS-damaging moves (dense FA/HA chains) instead of letting them
ride along; bisection recovers beneficial moves from rejected batches, adding TNS.

## Path report
Near-critical endpoints keep their slack (no 0.2ps+ erosion); more side-load downsizes kept;
lower TNS.

## Risks
Extra STA evals (snapshot is a cheap endpoint scan, bisection bounded by eval budget);
post-legalization drift can still shift slack.

## Files changed
- src/policy/SetupLegacyPolicy.cc: critical-set guard, depth-tracked bisection, tabu, counters.
- src/policy/SetupLegacyPolicy.hh: ReclaimStats counters/tabu set, `depth` parameter, `<set>`.

Counters: gt_moves_recovered_from_rejected_applied (the `_applied` one), gt_moves_dropped_from_accepted,
gt_bisect_splits, gt_culprits_tabu, gt_tabu_skipped.
