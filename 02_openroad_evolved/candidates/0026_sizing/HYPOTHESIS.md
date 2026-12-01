# Multi-output, multi-input measured pin-permutation search for swap_pins

## Problem
JPEG/AES WNS is set by FA_X1 / HA_X1 / XOR / AOI chains that have no faster master. The only
pin-assignment decision in rsz is a greedy per-path swap: move the single critical input onto the
fastest Liberty arc of the current output. That ignores (a) the other outputs of the cell (FA S vs
CO), whose downstream endpoints may be the worse ones, (b) the arrival times of the other inputs of
the class (moving the critical net onto pin B moves B's net onto the slower pin A, which can make the
output later if B's net is almost as late), and (c) classes with 3-4 pins, where the best assignment
is a permutation, not a single transposition.

## Current heuristic
`src/move/SwapPinsGenerator.cc: SwapPinsGenerator::buildCandidates / selectSwapPort` ->
`Resizer::findSwapPinCandidate` (`Resizer.cc`): compares only the arc delays of the critical input
port vs. each equivalent port, into the target output, at the critical input's slew.

## New approach (on by default, replaces the stock decision whenever the model can be built)
For the target driver cell, build the equivalence class {critical input} U equivalentSwapInputs()
(transitive, so every permutation of it preserves the logic function; up to 4 pins = 24
assignments). Measure from STA, at the target scene: arrival and slew (rise/fall) at every class pin,
and at every non-class input (fixed contribution); required and arrival (rise/fall) at **every**
output pin of the cell. For every assignment of the class nets to the class pins, predict each
output-transition arrival as max over arcs of (input arrival + NLDM gate delay at that input's slew and
the output's load) and the slack as `required - (measured_arrival + pred(assign) - pred(identity))`
(delta form, so wire/parasitic modelling error cancels). Score = worst slack over all outputs, then
the summed negative slack over outputs. Choose the best assignment that never lowers the cell's worst
output slack; decompose it into journaled `Resizer::swapPins` transpositions inside one candidate.
If no assignment improves, the stock swap is vetoed (it is predicted not to help). If the model
cannot be built (no constrained output, dont-touch net, class >4 pins) the stock logic is used.

Because SwapPins participates in the stock repair loop (every violating path stage, re-evaluated with
refreshed STA after each move — a coordinate-descent sweep along the chain) and in the champion's
post-shielding TNS recovery greedy (`tryRepairTarget` with the ratcheting WNS floor and endpoint
guard), the new evaluator acts in both places without any change to the policy. Note: the policy file
suggested by the planner (`SetupLegacyPolicy.cc`) is not editable in this cluster, so the move is
delivered through the generator that both loops already call.

## Why WNS/TNS should improve
FA/HA/XOR/NAND3/AOI pin assignments now optimise the true worst slack at the cell, counting the
second output and the late side inputs; stock swaps that would help the target path but hurt the
cell's other output (and hence a different endpoint) are no longer made. Pin swapping changes no
topology, area or stage count, so it frees slack without collateral load changes, leaving more room
for the champion's later upsizing/recovery.

## What to look for in the path report
On JPEG/AES worst paths: FA/HA/XOR stages whose critical net enters on a different pin than with the
champion (e.g. CI vs A/B on FA_X1), lower stage delay on those cells, unchanged cell masters. Counters:
`pin_perm_applied` (kept permutations), `cells_changed_vs_stock_choice`, `pin_perm_multi_swap_candidates`,
`pin_perm_vetoed_stock_swap`.

## Risks
- Lumped-load NLDM delay ignores RC shielding; the delta form limits but does not remove this.
- Swapping changes the pin cap seen by the upstream drivers (ignored, as in stock).
- Vetoing stock swaps could remove a swap that the per-path view would have liked; the measured
  worst-over-outputs model is expected to be the better judge.
- Cost: <=24 assignments x few arcs of Liberty lookups per call, no extra STA update — no timeout risk.

## Files changed
- `src/move/SwapPinsGenerator.cc`: measured multi-output/multi-input permutation search, stock veto/fallback, RSZ_EVOLVE counters (printed in the destructor, kept-moves verified against the netlist).
- `src/move/SwapPinsGenerator.hh`: declarations for the permutation search, counters, permutation records.
- `src/move/SwapPinsCandidate.cc`: permutation-mode constructor/estimate/apply (sequence of journaled swapPins) and kept-record capture.
- `src/move/SwapPinsCandidate.hh`: PermutationRecord, PortSwap, permutation-mode members.
