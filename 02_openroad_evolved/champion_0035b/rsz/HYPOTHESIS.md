# In-tool strategy racer for repair_timing -setup

## Problem
Stock `repair_timing` runs one fixed, open-loop phase order (the requested
`-phases`, e.g. `LEGACY PARALLEL_EVAL`) on every design. The study shows the
best order depends on the design: PARALLEL_EVAL-first wins on ibex/jpeg,
LEGACY on gcd/aes. On unseen designs and libraries the fixed order only
matches by luck, so test gains trail train gains.

## Current heuristic
`src/Optimizer.cc: Optimizer::run()` parses the phase tokens, adds the
implicit CRIT_VT_SWAP tail, and runs each policy once in the requested
order. After that, the champion portfolio polish
(`SetupLegacyPolicy::runPortfolio`) runs a single time.

## New approach
A measured, per-design strategy race starts from one post-preamble checkpoint:
1. Build the arms: the requested pipeline (the incumbent), plus up to three
   distinct alternative orders: `PARALLEL_EVAL`, `PARALLEL_EVAL LEGACY`,
   `LEGACY` (and `LEGACY PARALLEL_EVAL` when it is not the incumbent). Each
   arm gets the same implicit CRIT_VT_SWAP rule. Duplicates are dropped.
2. Run each alternative as a complete pipeline, using a fresh
   `RepairSetupContext`, under a *race checkpoint*. The race checkpoint is a
   raw OpenDB ECO level opened beneath all policy journals, plus a full
   snapshot of the `MoveCommitter` accounting. Measure the end state:
   DRV count, WNS, the mean of the worst 10% of violating endpoint slacks,
   TNS, hold WNS, instance count and over-area. Then undo the arm. After
   every undo, an exact-equality check against the checkpoint measurement
   runs (`race_restore_check_ok`). On a mismatch the race is aborted and only
   the incumbent runs.
3. Run the incumbent last and keep it in place.
4. Select lexicographically: fewest DRVs, then WNS (ties within
   1e-3 × the shortest real clock period), then the worst-decile slack, then
   TNS. An alternative is eligible only if its hold WNS is no worse than the
   incumbent's and it is not over the area limit.
5. If the incumbent wins, commit it (no replay). Otherwise undo it, replay the
   winner, and keep the replay only if it is still not worse than the
   measured incumbent under the same comparator. If it is worse, undo it
   and re-run the incumbent (best-of(replay, incumbent)).
6. Run the champion portfolio polish once on the kept state, followed by the
   final report.

A wall-clock watchdog stops further alternatives in two cases: when the
first arm took more than 900 s, or when the race has used more than
6 × (first arm) + 120 s. Only pathological runs reach it.

## Why WNS/TNS should improve
The incumbent is always measured and kept unless an alternative is strictly
better under a key with WNS as the primary term. So, apart from the
sub-tie-window trade, no design should get worse, and designs where another
order is better get that order. The choice comes from measurements on the
actual netlist, library and constraints at run time, so it should transfer
to held-out designs and PDKs.

## What to look for in the path report
- `Strategy race measured arm k [...]` lines give each arm's DRV, WNS,
  decile, TNS and hold. `Strategy race replay arm k` shows the replayed
  winner.
- `RSZ_EVOLVE race_winner_index` (0 = incumbent), `race_nonincumbent_won`,
  `race_winner_applied`, `race_nonincumbent_moves_applied` (moves committed
  by the replayed non-incumbent pipeline), `race_restore_check_ok`,
  `race_restore_mismatch`, `race_replay_fallback`, `race_deadline`.
- When a non-incumbent order wins, the worst paths should show that order's
  signature: more PARALLEL_EVAL batch sizing on long paths for
  PARALLEL_EVAL-first, more buffering/rebuffer from LEGACY for LEGACY-first.

## Risks
- Runtime: 4–5 full pipelines (up to 6 if the replay falls back). This is
  bounded only by the watchdog.
- Restore exactness: Resizer state that is not journaled (name counters,
  caches) is reset the same way as in every existing `restoreJournal`. The
  equality check catches any drift in WNS, TNS, DRV or instance count.
- Replay drift: the replay gets different new-instance names than the
  measured run. The best-of(replay, incumbent) fallback protects QoR.
- Wall-clock watchdog: it could cause nondeterminism, but only near the
  pathological limit.
- Unit/Tcl regression golden logs change: extra race arms print their own
  progress tables, and PARALLEL_EVAL prints its experimental warning.

## Files changed
- `src/MoveCommitter.hh/.cc`: new race checkpoint (`beginRaceCheckpoint`,
  `restoreRaceCheckpoint`, `commitRaceCheckpoint`, `totalCommittedMoves`).
  It uses a raw ECO level and a full accounting snapshot, and resets in
  `init()`.
- `src/Optimizer.hh/.cc`: `run()` now runs the strategy race, selection,
  replay with fallback and a single polish. Also adds
  `runPhasePipeline`, `measureRaceScore`, `raceReferencePeriod` and the
  RSZ_EVOLVE counters.
