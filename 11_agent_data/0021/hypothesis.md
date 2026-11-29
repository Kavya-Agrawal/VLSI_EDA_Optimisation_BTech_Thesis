# Iteration 21 — Global TILOS-style sensitivity sizing with Lagrangian endpoint weights, slew-propagation and upstream-cap terms, as a measured batch phase after champion recovery

cluster: `sizing`

## Planning Agent: iteration 21

### Observation
- The champion (iteration 20) beats baseline on every design, but most of the gain comes from Ibex (TNS -65.7 → -28.9 ns). JPEG stays flat: WNS -0.0866 → -0.0853 ns, TNS still -30.2 ns, and none of its top 10 paths was improved by the last iteration. AES and gcd improve only by fractions of a ps.
- In the remaining worst paths, `slow_slew` is the most common tag on all four designs (gcd 38, aes 40, ibex 61, jpeg 60). JPEG's paths are `deep_logic` FA_X1/HA_X1 adder chains of 19–23 stages. Nangate45 has no larger FA or HA master, so those stages cannot be upsized. Their delay is set by the slew coming in from the stage before and by the load on their outputs.
- The champion's recovery still works one cell at a time. It strengthens the critical driver on the worst path and takes the first move that improves things. The iteration-20 batch reclamation only downsizes side loads with positive slack. Nothing ranks sizing moves by how much they help *all* violating endpoints at once, including the slew effect they pass to the next stage.

### Cluster choice and why: `sizing`
- `setup_strategy` was used in iterations 19 and 20, so the rotation rule rules it out.
- Buffering has 6 tries and no acceptance. Its lead mechanism produced zero applied trees in iteration 17, and split-load cuts failed in iterations 15 and 18.
- Sizing failed in two specific ways, and both have a clear fix:
  - Iteration 10 changed the choice inside the stock loop and altered only 23 of 5086 selections.
  - Iteration 14 used a windowed DP that ignored propagated input slew. It ran under a fixed stock-WNS floor and lost 5.2 ps of Ibex WNS.
- What worked:
  - Iteration 13 showed that a separate measured phase after the stock run, with a WNS floor, is the safe container for new moves.
  - Iteration 20 showed that batch moves under a ratcheting floor can be accepted.
- The plan keeps that container and changes how cells are ranked and which size is chosen.

### Hypothesis
- **Problem:** The stock greedy and the champion recovery pick one driver per worst path and upsize it by its local stage delay. That misses three things:
  - cells that sit on many violating paths at once;
  - the downstream-slew gain when upsizing the cell that drives an FA_X1/HA_X1 stage, which cannot itself be upsized;
  - the upstream penalty from the larger input capacitance.
- **Current heuristic:** Worst-endpoint-first, first-improving local upsize. In iteration 20 this ends at a local optimum.
- **New approach (TILOS-style global sensitivity sizing with Lagrangian path weights):** After the champion recovery has run unchanged (rule from iteration 20), run a phase of R rounds (R ≤ 6). Each round:
  1. Take the violating endpoints. Give each a weight equal to its slack violation divided by total violation.
  2. Collect the data-path cells in their fan-in cones, excluding clock pins (vertices before launch CK→Q).
  3. For every cell and every alternative master in the same footprint (up or down), compute
     sensitivity = Σ_paths w_e × (Δ own-arc delay + Δ fanout-stage delay from the changed output slew − Δ upstream-driver delay from the changed input capacitance) ÷ Δ area.
     Use STA arc lookups with the real propagated input slew. Iteration 14 assumed default slew; this does not.
  4. Commit the top-K cells by sensitivity (K = max(8, 2 % of candidates)) in one journaled batch, skipping any cell adjacent to another chosen cell.
  5. Re-time the design. Accept the batch if WNS ≥ the ratcheting floor and TNS improves. Otherwise halve the batch (bisection) and retry, at most 3 times, then roll back.
- **Why WNS/TNS should improve:**
  - Path-count weighting moves effort onto shared cones, which is the Ibex/JPEG behaviour that iteration 9 showed, but it does so outside the stock loop.
  - The downstream-slew term finally gives credit for speeding up immovable FA/HA chain stages by strengthening their drivers.
  - The upstream-capacitance term blocks the upsizes that quietly hurt the stage before. This is what cost iteration 14 its WNS.
- **Trigger estimate:** about 10–40 committed resizes per round over ≤ 6 rounds. Relative to the stock resize counts, that is:

  | Design | Stock resizes | Expected altered decisions | Share |
  |---|---|---|---|
  | AES | 1388 | ≥ 70 | ≥ 5 % |
  | Ibex | 149 | ≥ 30 | ≥ 20 % |
  | JPEG | 282 | ≥ 40 | ≥ 14 % |

- **Risks:**
  - Batch interactions could push the measured result away from the prediction; bisection and rollback contain this.
  - Runtime on JPEG, with 8355 endpoints. Limit the phase to the top 400 violating endpoints and keep it under 90 s.
  - Placement legality after area growth; check this with detailed placement.

### Implementation sketch
- `src/LRSubproblem.cc/.hh`:
  - `computeSizingSensitivities(endpoints, weights)` computes the weighted per-cell, per-master sensitivity above, using `lookupArcDelayAndSlew` with the propagated slew.
  - `selectIndependentBatch(K)` picks the top-K cells with no two adjacent.
- `src/move/SizeUpGenerator.cc/.hh`: `alternativesForSensitivity(inst)` returns the same-footprint masters, both up and down, without changing the stock path.
- `src/policy/SetupLegacyPolicy.cc/.hh`:
  - `runSensitivitySizingPhase()` is called after `runGreedyTnsRecovery` and the iteration-20 reclamation. It journals each batch, bisects, and keeps the ratcheting WNS floor and a per-endpoint −1 ps guard.
  - It prints these RSZ_EVOLVE counters:
    - `sens_candidates`, `sens_batches`, `sens_committed`, `sens_bisect`, `sens_rollback`;
    - `sens_fa_ha_driver_moves` (resizes of cells that drive FA/HA inputs);
    - predicted vs measured dTNS for each batch;
    - `clock_stages_excluded`;
    - champion kept counts, unchanged.

### Success criteria
- Score vs champion ≥ +0.002.
- JPEG TNS better than -29.5 ns and JPEG WNS better than -0.0853 ns.
- AES and gcd WNS no worse than the champion.
- Ibex TNS no worse than -28.9 ns.
- `sens_committed` ≥ 30 on AES, Ibex and JPEG, with `sens_fa_ha_driver_moves` > 0 on JPEG.

### Fallback if it fails
- If the counters show the batches commit but measured dTNS is much smaller than predicted, the timing model is the weak point. Move to `timing_model` and calibrate the slew-propagation estimate.
- If almost nothing commits, change cluster to `buffering` and isolate side loads on FA/HA outputs with a measured atomic move.
- Do not retry a narrower version of this sensitivity sizing.

```json
{"cluster": "sizing", "title": "Global TILOS-style sensitivity sizing with Lagrangian endpoint weights, slew-propagation and upstream-cap terms, as a measured batch phase after champion recovery", "hypothesis": "Champion recovery sizes one driver per worst path by local stage delay and stalls at a local optimum, especially on JPEG FA_X1/HA_X1 chains that cannot be upsized. Replace one-cell-at-a-time upsizing with global sensitivity sizing: weight each violating endpoint by its share of TNS, and score every data-path cell/master swap in the violating cones by weighted (own-arc delay change + downstream-stage delay change from the new output slew - upstream delay penalty from the new input capacitance) per unit area, using real propagated slews. Commit the top-K non-adjacent swaps as one journaled batch, accept on measured TNS gain above a ratcheting WNS floor, and bisect or roll back otherwise. This credits strengthening the drivers of immovable chain stages and penalises upsizes that hurt the stage before, which were the gaps in iterations 10 and 14.", "files": ["src/LRSubproblem.cc", "src/LRSubproblem.hh", "src/move/SizeUpGenerator.cc", "src/move/SizeUpGenerator.hh", "src/policy/SetupLegacyPolicy.cc", "src/policy/SetupLegacyPolicy.hh"], "evidence_iterations": [13, 20, 14, 10, 9], "success_criteria": "score vs champion >= +0.002 with JPEG TNS better than -29.5 ns, no WNS loss on any design, and sens_committed >= 30 on aes/ibex/jpeg", "risk": "Batch interactions can make measured gains fall short of predicted ones, and runtime on JPEG grows; bisection, rollback, a 400-endpoint cap and a 90 s phase budget contain both.", "rule_updates": "Sizing-cost changes must use the propagated input slew rather than default slew, and must print per-batch predicted vs measured dTNS and how many committed moves resize cells that drive non-upsizable masters."}
```
