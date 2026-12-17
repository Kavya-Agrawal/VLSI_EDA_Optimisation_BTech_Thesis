"""Per-box seed texts: dossier, evaluation contract, rulebase, directions (written once by `box init`).
HOLD's texts live in init.py; this module holds the other boxes' and the lookup table."""
from __future__ import annotations

TARGETS_DOSSIER = """# Cluster `targets` — setup-repair target selection (B02_TARGETS)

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
"""

TARGETS_CONTRACT = """# Evaluation contract — B02_TARGETS

How every candidate is measured (original OpenROAD everywhere except `src/RepairTargetCollector.*`):

1. Load the **post-CTS, pre-repair** checkpoint (`cts.odb`: ORFS 4_1_cts with SKIP_CTS_REPAIR_TIMING=1), the
   stressed SDC and platform RC; `set_propagated_clock [all_clocks]`; `estimate_parasitics -placement`.   -> **pre**
2. `repair_timing -setup -repair_tns 100 -verbose` (stock setup repair driven by YOUR target selection);
   `detailed_placement`, `check_placement`, `estimate_parasitics -placement`.                              -> **post**
   This is the real CTS-stage setup repair call of ORFS (with real clock skew), not the ideal-clock post-placement
   proxy used by the old setup loop.

**Training:** nangate45 + asap7 designs. **Hidden validation:** sky130hd designs (a library never seen in training;
you only learn PASS/FAIL). **Final test:** held-out designs of all three libraries, never used in the loop.

**Hard gates:** no design fails; deterministic across replicates; hold WNS not worse than reference beyond 5 ps (or
below 0); no new DRV; legal placement; area growth <= 10%; no design's setup WNS worse than the reference by more than
0.5% of its period; logically equivalent (formal LEC); build + rsz unit tests + smoke tests pass; RSZ_EVOLVE counters.

**Score:** mean over training designs of `0.7 * dWNS/period + 0.3 * dTNS/(period * endpoints)` after step 2 vs the
box champion; must beat it by >= 0.002, and no design may regress by more than 0.0005.
"""

TARGETS_RULEBASE = """# Rulebase — B02_TARGETS (self-evolving)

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
"""

TARGETS_DIRECTIONS = """# Directions — B02_TARGETS

Promising directions (none tried yet):
- **Shared-driver ranking**: weight each driver by the number / total negative slack of violating paths through it
  (fanin-cone counting) and attack high-sharing drivers first.
- **Delay-share targeting**: order path drivers by how much of the path delay they contribute (load delay vs
  intrinsic delay, slew degradation) instead of path order.
- **Adaptive effort**: give endpoints with recoverable slack more passes and stop spending passes on endpoints whose
  slack stopped moving.
- **Near-critical inclusion**: include endpoints just above the margin that share cones with the worst ones, so fixes
  are not undone by the next-worst path.
"""

SEEDS: dict[str, dict[str, str]] = {
    "B02_TARGETS": {"dossier": TARGETS_DOSSIER, "contract": TARGETS_CONTRACT,
                    "rulebase": TARGETS_RULEBASE, "directions": TARGETS_DIRECTIONS},
}
