# Cluster `targets` — setup-repair target selection (B02_TARGETS)

Owned files: `src/RepairTargetCollector.cc` (2956 lines), `src/RepairTargetCollector.hh` (456 lines).
See `files/RepairTargetCollector.*.outline.md` for every function with its line number.

## Role in the Resizer
Setup repair (`repair_timing -setup`, policies under `src/policy/`, frozen for this box) asks this class WHAT to
work on; the move generators (sizing, buffering, cloning, pin swap, ...) decide HOW. Every setup-repair call in the
ORFS flow goes through it (floorplan, CTS stage, global-route stage).

## What it decides today (original OpenROAD)
1. `init(slack_margin)` -> `collectViolatingEndpoints()` (L910): scan every timing endpoint, keep those with
   slack < margin, sorted worst slack first (parallel scan on large designs). Optional startpoint collection.
2. Endpoint iteration (`hasMoreEndpoints`, `advanceToNextEndpoint`, `setToEndpoint`, `useWorstEndpoint`) with a
   per-endpoint pass budget (`setMaxPassesPerEndpoint`, `shouldSkipEndpoint`): the legacy policy walks endpoints
   worst-first and repairs each one's worst path.
3. `findWorstSlackPath(endpoint)`; `collectPathDriverTargets(path, slack)` (L1229): every driver pin on the worst
   path (latch D-side segments expanded) becomes a repair target, in path order.
   `collectCritPathDriverPinTargets` (L1268) dedups drivers across many endpoints (used by batch policies).
4. `repairsPerPass(max)` (L389): how many moves per pass for the current endpoint, linear in its slack between the
   best and worst violating endpoint.
5. Violator pin collections for other phases: by pin slack, by slack margin of the worst endpoint, by fanin cone of
   critical endpoints (adaptive threshold ~200 pins), by startpoint fanout; ordering by `ViolatorSortType`
   (load delay, WNS, TNS, heuristic) with `pinData` (slack, tns, intrinsic/load delay, level).
6. Slack queries scoped to `-path_group` (`endpointSlack`, `worstSlack`, `totalNegativeSlack`).

## Known weaknesses (starting hypotheses, not facts)
- Worst-endpoint-first with only each endpoint's single worst path ignores how many violating paths share a driver:
  a gate on hundreds of failing paths is treated like one on a single path.
- Targets are all drivers on the path in path order, not ranked by how much slack a move there can buy
  (delay share, load delay vs intrinsic delay, available stronger cells).
- `repairsPerPass` is a fixed linear rule in endpoint slack.
- Endpoint pass budgets are uniform; endpoints that never improve keep consuming effort.

## Interfaces you must keep
Public methods and their meaning are used by the frozen policies (SetupLegacyBase/Policy, LastGasp, CritVtSwap,
ParallelEval, Directional, ...). You may change WHAT they return (which endpoints, which order, which targets) but not
their signatures. Determinism: equal-slack ties must be broken deterministically (e.g. by pin name), and the parallel
scan must give identical results to the serial one.
