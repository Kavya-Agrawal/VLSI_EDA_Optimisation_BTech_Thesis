# Iteration 24 — Lagrangian (TILOS) sensitivity batch sizing as a fourth ILS move after champion shielding, with per-endpoint critical-set and positive-endpoint guards

cluster: `sizing`

# Iteration 24 plan: Lagrangian sensitivity sizing ported onto the champion, guarded per endpoint

## Observation

- **JPEG sets the global WNS, and it hasn't moved since iteration 13.** It is stuck at −0.0853 ns from iteration 20 through iteration 23. All five worst endpoints are JPEG `macu.mult_res[*]` paths with 20–22 stages. They run through FA_X1/HA_X1/OAI21/OAI221 cells and start at `ddin[8]/Q`. Their side loads are near-critical too, so shielding (iteration 23) and reclaiming (iteration 20) can't separate them: 67 shield trials were rejected for WNS and 18 by the endpoint guard.
- **On these paths, one-cell-at-a-time upsizing is blocked by the cell above it.** Upsizing OAI221 adds load to the HA_X1 that drives it, and HA_X1 has no faster version. Only sizing several cells along the path together can help. Iteration 14 tried a path-window dynamic programme, but it used the default input slew and a fixed floor, and it lost WNS.
- **Iteration 21, a near miss, is the best evidence in the sizing cluster.** It used TILOS-style sensitivity sizing with Lagrangian endpoint weights. Against the champion of the time it scored gcd +8.9e-4, aes +1.1e-4 (TNS +0.204 ns) and ibex +19.0e-4 (WNS +5.5 ps, TNS +11.4 ns). It was rejected only because JPEG lost 2.9 ps of WNS. Its batches committed even when they hurt the endpoints at the top of the critical set, because acceptance looked at aggregate WNS/TNS rather than at each endpoint.
- **Iteration 23's Ibex regressions came from unguarded positive-slack outputs.** `instr_addr_o[24]` went from +30.5 ps to −13.0 ps. `collectViolatingEndpoints` only guards endpoints that are already violating.

## Cluster choice and why

**Sizing.** The last two iterations were setup_strategy (22) and buffering (23), so sizing satisfies the rotation rule.

- **Recombine a partial win:** this ports the iteration 21 mechanism, which won on gcd, aes and ibex, onto the iteration 23 champion. It fixes the specific failure that caused the rejection (no per-endpoint protection of the critical set) and does not narrow the idea.
- **Avoid known dead ends:**
  - iteration 14: default slew and a fixed floor;
  - iteration 10: neighbour weighting inside stock selection changed only 23 choices;
  - iteration 19: replacing champion recovery instead of running after it.

## Hypothesis

- **Problem:** after the champion's ILS (`runGreedyTnsRecovery` → `reclaimSlack` → `shieldTolerantLoads`), the remaining WNS sits on deep chains of weak complex gates and non-upsizable FA/HA cells. Changing any single cell can't speed these up.

- **Current heuristic:** each pass picks the bottleneck driver on the worst path (`run_greedy`). It tries the stock size-up candidate in isolation and accepts it if measured WNS stays above the floor. The cost of extra load on the upstream FA/HA stage, and on other endpoints that share the cone, is only seen afterwards, as a rejection.

- **New approach: global sensitivity sizing by Lagrangian relaxation, run as a fourth ILS move.**
  1. **Endpoint prices.** Each violating or near-critical endpoint *e* gets a price λₑ. Prices are exponential in criticality, λₑ = exp(−slackₑ / τ), with τ = 0.1 × |WNS|. This makes the decision WNS-first: the worst endpoints dominate. A cell's weight is the sum of the prices of the endpoints whose worst paths pass through it.
  2. **Move score.** For every data-path instance in the weighted cone, and every equivalent master and pin swap, compute a TILOS sensitivity:
     - gain = λ-weighted own-arc delay gain, using the propagated input slew;
     - minus the λ-weighted upstream delay penalty from the added input capacitance on the driving stage (heavily weighted when that driver is non-upsizable);
     - minus the side-load penalty on other nets;
     - all divided by the change in area.
  3. **Batch commit with per-endpoint guard.** Rank all moves globally. Commit a batch of the top *k* moves that don't conflict (no two on the same net), with *k* halving from 32 to 1. Measure the batch with real STA from an identical checkpoint.
  4. **Acceptance, which replaces iteration 21's aggregate rule.** Accept a batch only if:
     - (a) WNS ≥ the ratcheting floor, where floor = max(champion final WNS, best committed WNS);
     - (b) no endpoint within 3 ps of WNS worsens by more than 0.1 ps;
     - (c) no endpoint whose pre-move slack is below +50 ps, including positive-slack outputs, crosses below min(0, its old slack − 1 ps);
     - (d) the price-weighted slack sum improves.

     If any check fails, halve the batch, starting from its best-ranked prefix.
  5. **Update prices and repeat.** After each accepted batch, update λ from the new slacks (subgradient step). Iterate for at most 6 rounds, then re-run champion `run_greedy(floor_wns)` once.

- **Why WNS/TNS should improve:**
  - The exponential prices concentrate gain on the worst endpoints, so WNS comes first.
  - Joint scoring lets the method downsize the tolerant fanout of an FA/HA output and upsize the OAI stage after it in the same batch. Greedy can't see that pairing.
  - The per-endpoint critical-set guard blocks exactly the trade that cost JPEG 2.9 ps of WNS in iteration 21. JPEG should therefore be at worst unchanged, while Ibex and aes keep most of iteration 21's gains (Ibex TNS −24.6 ns → about −17 ns; WNS 3–5 ps better).

- **Trigger estimate:** iteration 21 committed batches on every design. On ibex (149 stock resizes) I expect 30–60 changed resize or swap decisions, which is more than 20%. On aes (1388 resizes) I expect 80–200 changed decisions, which is more than 5%.

- **Risks:**
  - The guard may reject every batch on JPEG, giving zero gain there. That is acceptable, because the target is no regression on JPEG.
  - Runtime: each halving step is a full STA run, so evaluation is capped at 150 STA calls per design.
  - Ratcheting interactions with the iteration 23 shield buffers.

## Implementation sketch

- **`src/policy/SetupLegacyPolicy.cc` / `.hh`:**
  - Add `sensitivitySizing(sta::Slack& floor_wns, ...)`, porting it from `02_openroad_evolved/candidates/0021_sizing/candidate.patch` around line 329. Call it from `runTnsRecovery()` after `shieldTolerantLoads()`, leaving the champion's calls unchanged and printing their kept counts first.
  - Replace iteration 21's acceptance with `batchPassesCriticalGuard()`. It snapshots slacks for every endpoint below +50 ps before the batch (positive outputs included) and checks rules (a)–(d).
  - Use the propagated input slew in the delay lookups, not the default slew.
  - Exclude clock-network pins, meaning vertices before the launch CK→Q (iteration 19 rule).
- **Print `RSZ_EVOLVE lr_*` counters per design:** rounds, batches tried/accepted/halved, moves committed, moves on drivers of non-upsizable masters, guard rejections by rule (a)/(b)/(c), and predicted vs measured dTNS per batch.

## Success criteria

- Score vs champion ≥ +0.0003.
- JPEG WNS no worse than −0.0853 ns (0 ps loss tolerated beyond noise).
- Ibex WNS better than −0.0552 ns and TNS below −22 ns in magnitude.
- aes TNS better than −0.942 ns.
- No positive-slack endpoint crosses zero, and `instr_addr_o[24]` recovers.
- The counters show at least 30 committed moves on ibex and at least 80 on aes.

## Fallback if it fails

- **If JPEG is guard-rejected and aes/ibex gain too little:** the guard is the binding constraint. Next, switch cluster to timing_model and improve the upstream-capacitance and slew-propagation estimate so the predicted batches survive measurement.
- **If Ibex positive outputs still regress:** the residual damage comes from the trailing `run_greedy` re-run. Apply the +50 ps guard to it too, and log that as a rule.
- **Do not** retune τ or *k* alone after a rejection.

```json
{"cluster": "sizing",
 "title": "Lagrangian (TILOS) sensitivity batch sizing as a fourth ILS move after champion shielding, with per-endpoint critical-set and positive-endpoint guards",
 "hypothesis": "After champion recovery, reclaim and shield, the remaining WNS lies on deep FA_X1/HA_X1/OAI chains where single-cell greedy upsizing is blocked by load on non-upsizable upstream stages. Replace greedy bottleneck-first sizing with a global Lagrangian sensitivity ranking: endpoint prices exponential in criticality (tau = 0.1*|WNS|), and move gain = price-weighted own-arc delay gain at the propagated slew minus the price-weighted upstream input-cap and side-load penalties, divided by the change in area. Commit non-conflicting top-k batches (k from 32, halving) measured on real STA, accepting only if WNS stays above a ratcheting champion-anchored floor, no endpoint within 3 ps of WNS worsens, no endpoint below +50 ps (including positive outputs) crosses into a new violation, and the price-weighted slack improves; update prices after each batch. This ports iteration 21's mechanism, which won on gcd, aes and ibex, while blocking the critical-set trade that cost JPEG 2.9 ps of WNS.",
 "files": ["src/policy/SetupLegacyPolicy.cc", "src/policy/SetupLegacyPolicy.hh"],
 "evidence_iterations": [21, 20, 23, 14, 19],
 "success_criteria": "score vs champion >= +0.0003, JPEG WNS not worse than -0.0853 ns, Ibex WNS > -0.0552 ns, aes TNS > -0.942 ns, no positive endpoint crossing zero, lr counters >=30 commits on ibex and >=80 on aes",
 "risk": "the per-endpoint guard may reject every JPEG batch (zero gain there), and batch halving adds STA calls (cap 150 per design)",
 "rule_updates": "Every measured post-recovery phase, including any trailing run_greedy re-run, must guard all endpoints with pre-move slack below +50 ps (positive outputs included) against new violations, and must print guard rejections by rule."}
```
