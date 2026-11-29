# Iteration 22 — Adaptive group-testing (delta-debugging) acceptance with critical-set Pareto guard for post-recovery sensitivity batches

cluster: `setup_strategy`

# Iteration 22 plan: group-testing batch acceptance in the post-recovery phase

## Observation
- **Iteration 21 is not a sizing failure.** It is a failure of how batches are accepted. The TILOS phase in 0021 beat the champion on three designs: Ibex TNS went from −28.9 to −17.5 ns and WNS improved by 5.5 ps, AES TNS from −0.963 to −0.760 ns, and gcd TNS from −0.338 to −0.320 ns. It lost on JPEG only because WNS fell from −0.0853 to −0.0882 ns. That single regression is the `dct_block_1.dct_unit_2.macu.mult_res[16]` endpoint going from −0.0831 to −0.0882 ns, while the other JPEG endpoints improved and JPEG TNS still gained 0.94 ns.
- **The 0021 counters show the acceptance step is crude.** From the JPEG log:
  - `sens_batches_tried=360`, `sens_batches_rejected=270`, `sens_committed_applied=253`.
  - Each batch is accepted or rejected as one unit.
  - The 270 rejected batches threw away every move in them, even when only one or two moves caused the damage.
  - The 90 accepted batches carried 253 moves into the design, including at least one that pushed a near-WNS JPEG endpoint below the champion.
  - Ibex: 360 tried, 301 rejected, 105 committed. gcd: 268 tried, 257 rejected, 14 committed.
- **The JPEG worst paths are all one structure.** They are deep FA_X1/HA_X1 multiplier chains (deep_logic, slow_slew) with endpoints packed within about 1 ps of each other. A batch can raise TNS while also lowering one of these WNS-critical endpoints.
- **History:**
  - Iterations 13 and 20 both succeeded with "champion recovery first, then a measured phase under an anchored floor".
  - Iterations 12 and 16 failed because acceptance used aggregate or rolling criteria.
  - Iteration 19 failed because its search replaced the champion recovery instead of running after it.

## Cluster choice and why
**`setup_strategy`.** The previous iteration was sizing, so this keeps the rotation rule. The lever is the acceptance and search procedure: which subset of a proposed batch gets committed. Cell selection is not the problem. This also recombines the strongest near-miss (0021, which won on gcd, AES and Ibex), as `near_misses.md` invites. It is not a narrower version of 0021: the sensitivity ranking stays the same, and the decision procedure that turns proposals into commits is replaced.

## Hypothesis
- **Problem:** In batched post-recovery optimisation, accepting or rejecting whole batches commits harmful moves that are hidden inside beneficial batches, which caused the JPEG WNS regression. It also discards beneficial moves that are hidden inside harmful batches: 75–96 % of batches were rejected.
- **Current heuristic (0021 port):** Rank cells by Lagrangian-weighted sensitivity, apply a batch of k resizes, run measured STA, and keep the batch if design TNS improves and WNS is at or above the floor. Otherwise reject all of it.
- **New approach: adaptive group testing (delta debugging) with Pareto acceptance over the critical set.**
  1. Run the champion `runGreedyTnsRecovery` and its ILS reclamation unchanged first (rule from iteration 20), then print its kept counts.
  2. Snapshot the slacks of the critical set C: every endpoint within 3 ps of the current WNS, plus every endpoint that is currently violating.
  3. For each proposed batch B, journal it, measure it, and classify it:
     - **(a) Accept:** TNS improves, no endpoint in C gets worse than max(its own snapshot, champion-final WNS floor) − 0.2 ps, and the ratcheting WNS floor holds.
     - **(b) Reject outright:** TNS does not improve.
     - **(c) Mixed:** TNS improves but some endpoint in C is violated. Split B in half, restore the checkpoint, and test each half recursively, down to single moves, with at most log₂k levels.
  4. A rejected batch that improved TNS on any half is also bisected.
  5. Every endpoint violation is attributed to a specific minimal move set. That set is put on a tabu list for the rest of the phase, and the λ weight of its endpoint is raised so later rankings avoid it.
- **Why WNS/TNS should improve:**
  - On JPEG, the move that damaged `mult_res[16]` is isolated and dropped while the 0.94 ns TNS gain is kept, so the per-design score turns from −0.00142 to ≥ 0.
  - On Ibex and gcd, beneficial moves inside the 301 and 257 rejected batches are recovered, so TNS should beat 0021's −17.5 ns.
- **Risks:**
  - Runtime: in the worst case each batch costs about 2·log₂k extra STA runs. A hard cap of 40 bisections per round is needed so JPEG stays within the 10-minute limit.
  - Drift after legalization can still push a final endpoint below the floor. The 0.2 ps margin per endpoint absorbs part of it.
  - Interaction effects (a pair of moves that helps only together) are lost when a batch is split. The halves are always tested on top of the committed state, so the result can be no worse than whole-batch rejection.

## Implementation sketch
- **`src/policy/SetupLegacyPolicy.cc` / `.hh`:**
  - Port the sensitivity ranking from the 0021 patch (`candidates/0021_sizing/candidate.patch`) as `proposeSensBatch()`. Use the propagated input slew, per the rule from iteration 21.
  - Add `evaluateBatchGroupTest(moves, depth)`. It journals and restores one identical checkpoint for each sub-test (rule from iteration 8) and uses `critSetSnapshot()` / `critSetViolated()`.
  - Add a tabu set keyed by instance pointer, iterated deterministically in instance-ID order.
  - Order of the phase: `runTnsRecovery()` (champion, unchanged), then the ILS reclamation, then `runGroupTestSizing()`.
- **Counters to print:**
  - `RSZ_EVOLVE gt_batches`, `gt_accept_whole`, `gt_reject_whole`, `gt_bisected`, `gt_subsets_committed`, `gt_moves_recovered_from_rejected`, `gt_moves_dropped_from_accepted`, `gt_tabu`, `gt_crit_set_size`, `gt_floor_ps`.
  - Per-phase runtime.

## Trigger estimate
Using the 0021 counters as the stock statistics for this phase:
- **JPEG:** the 270 rejected and 90 accepted batches are all exposed to bisection, so an estimated ≥ 30 % of phase decisions change.
- **Ibex:** 301/360 rejected batches are exposed.
- **AES:** about the same scale (360 batches tried).

Compared with the stock resize counts (1388 on AES, 149 on Ibex), the committed set is expected to change by ≫ 5 %.

## Success criteria
- Every design scores ≥ −0.0005 against the champion.
- JPEG WNS ≥ −0.0853 ns and JPEG TNS ≤ −29.5 ns.
- Ibex TNS better than −20 ns.
- `gt_moves_recovered_from_rejected` > 0 and `gt_moves_dropped_from_accepted` > 0 on JPEG.
- Overall score against the champion ≥ +0.0020.
- JPEG runtime under the cap.

## Fallback if it fails
- **If JPEG still regresses after legalization**, while the floor held before legalization: the issue is drift in the timing model. Move to `timing_model`, estimating displacement-aware wire parasitics for resized cells.
- **If bisection recovers nothing**: harm and benefit are coupled. Switch the paradigm to a Lagrangian dual update driven by the measured attributions, not by bisection.

```json
{"cluster": "setup_strategy", "title": "Adaptive group-testing (delta-debugging) acceptance with critical-set Pareto guard for post-recovery sensitivity batches", "hypothesis": "Iteration 21's sensitivity batches won on gcd/aes/ibex but whole-batch accept/reject both discarded 75-96% of batches and committed a hidden harmful move that dropped JPEG WNS 2.9 ps. Replace monolithic batch acceptance with adaptive group testing: run champion recovery+ILS unchanged, then for each sensitivity batch accept it whole only if TNS improves and no endpoint in the critical set (within 3 ps of WNS or violating) falls below max(own snapshot, champion floor)-0.2 ps; otherwise recursively bisect on identical restored checkpoints down to single moves, commit beneficial subsets, and tabu plus re-price the minimal culprit sets. This isolates WNS-damaging moves on dense FA/HA chains while recovering beneficial moves from rejected batches, so JPEG keeps its TNS gain without the WNS loss and Ibex/gcd gain more TNS.", "files": ["src/policy/SetupLegacyPolicy.cc", "src/policy/SetupLegacyPolicy.hh"], "evidence_iterations": [21, 20, 13, 12, 16, 19], "success_criteria": "All designs >= -0.0005 vs champion, JPEG WNS >= -0.0853 ns, Ibex TNS better than -20 ns, total score >= +0.0020, gt_moves_recovered_from_rejected>0 and gt_moves_dropped_from_accepted>0 on JPEG", "risk": "Bisection STA cost may exceed JPEG timeout and post-legalization drift may still breach the per-endpoint guard", "rule_updates": "Batched measured phases must report moves committed from rejected batches and moves dropped from accepted batches, and must guard every critical-set endpoint (within 3 ps of WNS) individually, not only global WNS."}
```
