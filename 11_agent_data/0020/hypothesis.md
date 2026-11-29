# Iteration 20 — Iterated Local Search: champion greedy recovery alternated with measured batch slack-reclamation (downsizing positive-slack side loads of violating nets) under a champion-anchored ratcheting WNS floor

cluster: `setup_strategy`

# Iteration 20 plan: Iterated Local Search with slack reclamation (setup_strategy)

## Observation
- **What already works.** The champion is iteration 13. It runs the unchanged stock LEGACY loop, then `SetupLegacyPolicy::runTnsRecovery`, a greedy phase that tries moves on the top 50 bottleneck drivers. Every trial is journaled and measured, and the WNS may not fall below the stock result. It is the only change that has improved every design: Ibex TNS went from −65.7 to −44.4 ns, and WNS improved on all four designs.
- **Replacing champion recovery always loses.** Iterations 14, 16 and 19 each put something in front of that greedy recovery or in place of it (window DP, Lagrangian prices, a beam search). All three lost to the champion. Iteration 19 lost the most: −0.00145 overall, all 21.3 ns of Ibex TNS, because Ibex replay failed and AES got zero trials.
- **The greedy search stops at a local optimum.** In iteration 17 the recovery kept 17/22/30/34 moves on gcd/AES/Ibex/JPEG, and then the 5 rounds ended. It only ever makes critical cells stronger. Nothing ever takes back drive strength that is no longer needed.
- **Stock leaves oversized cells behind.** Stock repair is greedy worst-path-first. It makes 1388 resizes on AES, 282 on JPEG and 149 on Ibex. Many of those upsized cells later end up with positive slack, and their larger input pins still load drivers on violating paths.
- **JPEG's worst paths can't be upsized.** They are 19–23-stage multiplier chains through FA_X1/HA_X1 cells, which have no stronger variant (iteration 19 feedback). The only way to speed up those stages is to give them less load. The current `kSizeDownFanout` move only acts on the fanout of the driver being targeted, and only within its 3 attempts per driver. It never looks across the design for oversized cells to shrink.

## Cluster choice and why
**setup_strategy.** This changes the search procedure, not the generators or the timing model.
- It doesn't break the rotation rule: iteration 18 was buffering, so this is only the second setup_strategy pick in a row.
- It doesn't retreat to a narrower version of iteration 19's beam. The paradigm moves from depth-limited lookahead to **Iterated Local Search**: run the champion greedy to a local optimum, perturb the design by reclaiming slack, run the greedy again.
- The champion trajectory runs first and is left exactly as it is. That avoids the iteration 13 dead end (no shared-cone ranking inside the stock loop) and the iteration 19 dead end (no bypassing the greedy recovery).

## Hypothesis
- **Problem.** After recovery finishes, the remaining negative slack sits on deep chains. Their stages either can't be upsized (FA/HA) or have hit the greedy's local optimum. Their delay is inflated by side loads, many of which are cells that stock or recovery upsized and that now have positive slack.
- **Current heuristic.** Recovery is a monotone greedy: it only applies moves that strengthen critical drivers and accepts the first one that improves TNS. Once no single move helps, it stops. It has no step that gives slack back.
- **New approach: Iterated Local Search with slack reclamation.** After the champion's `runTnsRecovery()` finishes:
  1. **Anchor the floor.** Record the champion-state WNS as `W*` and the TNS as `T*`.
  2. **Find reclaim candidates.** These are instances where all of the following hold:
     - a smaller equivalent master exists;
     - the worst slack on every output pin is greater than k × the delay increase the stock `DelayEstimator` predicts for that downsize, with k = 2 as a safety factor rather than a tuned value;
     - at least one input pin loads a net whose driver is on a currently violating data path. Clock-network pins before launch CK→Q are excluded.
  3. **Rank them** by the predicted reduction in driver delay multiplied by the number of violating endpoints in that driver's fanout cone.
  4. **Apply in batches.** Apply candidates in journaled batches of 16. Measure STA after each batch. Keep the batch only if WNS ≥ max(`W*`, best committed WNS) and TNS improves. If a batch fails, split it in half and retry each half (at most log₂ 16 = 4 levels). That gives batch-level measured acceptance without per-move cost.
  5. **Re-run the greedy.** Call the unchanged `runTnsRecovery()` greedy again, with the WNS floor ratcheted to the current WNS. Lighter loads now make upsizing moves that were rejected before profitable.
  6. **Repeat** for at most 2 cycles. Stop when a cycle gains less than 0.1% of TNS.
- **Why WNS/TNS should improve.**
  - Every accepted state has WNS at or above the champion's and TNS better than it, so the result vs champion is monotone by construction.
  - Downsizing a side load lowers the capacitance on critical nets. That speeds up the one kind of stage the greedy can't fix (FA/HA drivers on JPEG). The re-run greedy then reaches a better local optimum.
- **Trigger estimate.**
  - AES has about 1388 stock resizes plus 132 pin swaps. I expect roughly 15–30% of upsized cells to end with slack above 2× their downsize penalty and to sit next to a violating net. That is about 150–300 reclaim decisions evaluated and 50–150 committed, or 4–10% of AES's 1869 sizing/buffer moves, and the re-run greedy adds more on top.
  - On Ibex (149 resizes, 1484 violators), off-critical upsized gates are common in the side cones of the shared datapath. I expect about 30–80 reclaims plus a second greedy pass of up to 30 moves, over 20% of Ibex's stock moves.
  - JPEG: about 50–150 reclaims around the FA/HA chains.
- **Risks.**
  - Downsizing can create slew or capacitance violations. Mitigation: reject any batch that raises the DRV count.
  - Runtime from the extra STA calls. Mitigation: caps of 2 cycles × at most 20 batches.
  - Reclaims can make the second greedy pass worse. The measured floor plus journal rollback means the worst case is the champion result.
  - The gcd candidate pool may be tiny (24 resizes). Expect no change there.

## Implementation sketch
- **`src/policy/SetupLegacyPolicy.cc`**
  - Rename the champion body to `runGreedyTnsRecovery(Slack floor)` and keep its logic identical.
  - The new `runTnsRecovery()` does three things: calls the greedy once (identical to the champion), loops over `runSlackReclaim(floor)` → greedy for up to 2 cycles, and prints the counters.
  - `runSlackReclaim` collects candidates (equivalent-cell lookup through the resizer's swappable-cells API; slack per output pin from STA; data-path check skipping clock-network vertices), ranks them, and applies batches as nested journals using bisection rollback through the existing journal begin/restore used by the champion.
  - Downsizes go through `MoveCommitter` / the existing resize path so placement legality and move tracking are unchanged.
- **`src/policy/SetupLegacyPolicy.hh`** gets the new declarations and counters.
- **Counters** (prefixed `RSZ_EVOLVE`):
  - `reclaim_candidates`, `reclaim_batches_tried`, `reclaim_batches_kept`, `reclaim_cells_committed`, `reclaim_rejected_wns`, `reclaim_rejected_drv`;
  - `ils_cycle_k_greedy_kept`, the floor value, and TNS before and after each cycle;
  - `clock_stages_excluded`;
  - stock-phase move counts, to prove the stock trajectory is byte-identical.

## Success criteria
- First-pass greedy counters exactly match the champion: gcd/AES/Ibex/JPEG kept 17/22/30/34.
- `reclaim_cells_committed` is above 0 on AES, Ibex and JPEG.
- No design's WNS is worse than the champion's.
- Combined score vs champion is at least +0.002. Rough targets:
  - Ibex TNS ≤ −40 ns;
  - JPEG TNS ≤ −30.3 ns, with worst slack better than −85.3 ps;
  - AES TNS ≤ −0.95 ns.
- JPEG finishes inside the 10-minute timeout.
- On the path report, the FA/HA-output stages of JPEG's `mult_res` endpoints show less load capacitance or delay.

## Fallback if it fails
- **Zero commits:** log the run as an activation failure. Next, check the equivalent-cell lookup and how the slack threshold is distributed. Do not count it as evidence against the idea.
- **Commits but no gain vs champion:** reclaiming slack does not open greedy opportunities. Next, switch cluster to `timing_model` (never tried) and use a load-sensitivity estimate for recovery ranking.
- **DRV failures:** restrict reclaims to cells whose smaller master keeps output slew within the library's max-slew limit.

```json
{"cluster": "setup_strategy",
 "title": "Iterated Local Search: champion greedy recovery alternated with measured batch slack-reclamation (downsizing positive-slack side loads of violating nets) under a champion-anchored ratcheting WNS floor",
 "hypothesis": "Champion greedy TNS recovery stops at a local optimum because it only strengthens critical drivers and cannot speed up immovable FA_X1/HA_X1 chain stages whose delay is inflated by side loads, often cells that stock or recovery upsized and that now have positive slack. After the unchanged champion recovery, a perturbation step downsizes positive-slack cells (slack > 2x predicted downsize penalty) whose input pins load violating data-path nets, ranked by predicted driver-delay reduction times downstream violating endpoints, applied in journaled batches of 16 with bisection rollback and kept only if WNS >= max(champion WNS, best committed) and TNS improves. The unchanged greedy is then re-run on the lighter loads, alternating for up to 2 cycles. Because the champion trajectory is preserved and every accepted state is floored at champion WNS, the result is monotone vs champion, and lower load on critical nets should cut JPEG multiplier-chain and Ibex shared-cone delay.",
 "files": ["src/policy/SetupLegacyPolicy.cc", "src/policy/SetupLegacyPolicy.hh"],
 "evidence_iterations": [13, 17, 19, 14, 16],
 "success_criteria": "First-pass greedy kept counts identical to champion (17/22/30/34); reclaim_cells_committed>0 on aes/ibex/jpeg; no design WNS below champion; score vs champion >= +0.002 (e.g. ibex TNS <= -40 ns, jpeg <= -30.3 ns); jpeg within timeout",
 "risk": "Downsizing may create DRV/slew violations or regress endpoints above the guard window; mitigated by DRV-count rejection, champion-anchored ratcheting floor and journal rollback, worst case equals champion",
 "rule_updates": "Post-stock phases added after champion recovery must call the champion recovery unchanged first and print its kept counts, so any later phase is measured against an identical champion state."}
```
