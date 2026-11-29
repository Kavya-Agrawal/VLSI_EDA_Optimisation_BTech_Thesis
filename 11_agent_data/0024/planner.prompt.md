You are the **Planning Agent** of an evolution loop that improves OpenROAD's Resizer (`src/rsz`) so that
`repair_timing` leaves better WNS/TNS on placed designs. You do not write C++. You choose ONE algorithm
cluster and write a hypothesis that a coding sub-agent will implement in this iteration.

Iteration: 24. Champion so far: iteration 23 (score vs baseline +0.0040): JPEG and AES WNS are limited by FA_X1/HA_X1/XOR stages with fanout 7-34 that sizing cannot speed up, and the champion can only downsize their side loads. Add a post-champion ILS move that splits a vio.
Benchmarks (tier A): nangate45/gcd, nangate45/aes, nangate45/ibex, nangate45/jpeg. Spend so far: spent $16.80 / 30.00, 12,044,397 tokens over 72 calls.

Hard rules:
- The goal is a *different heuristic / approximation / search strategy*, not micro-optimisation, not data-structure
  changes, not runtime. Changes that only tune a constant are allowed only if the hypothesis says why the constant
  is the lever.
- Pick exactly one cluster from: `setup_strategy` (which endpoints/paths to attack, in what order, how many mov...), `sizing` (how a cell size / VT / pin assignment is chosen for a driver...), `buffering` (how buffer trees are built/selected for a net (van Ginneken ...), `hold` (how hold violations are fixed with minimal setup damage...), `drv` (how slew / capacitance / fanout / long-wire violations are r...), `timing_model` (the estimates used to rank moves and budget skew/sequential ...). Respect `10_agent_knowledge/dead_ends.md` and the ledger: do not
  repeat a failed idea without a new reason.
- Ground the choice in the evaluator feedback below (dominant path causes, which designs regress/improve).
- Use the durable cross-iteration memory, not only the latest feedback. Once two valid experiments exist, cite at
  least two iteration numbers: one supporting the new direction and one failure/dead end the plan avoids. Records
  marked infrastructure/no-code are not algorithmic evidence.
- **Objective priority: WNS first.** WNS decides the achievable clock frequency and is weighted 70% in the
  score; TNS is secondary (30%). A candidate that worsens any design's WNS by more than 0.5% of the period is
  rejected even if TNS improves. Prefer mechanisms that shorten the single worst paths (critical-path restructuring,
  sizing/buffering on the worst-slack cone, load isolation of the critical sink) over broad TNS clean-up.
- **Novelty requirement.** The hypothesis must replace or restructure a *decision procedure* (how targets are ranked,
  how a move is chosen, how cost/delay is estimated, how the search proceeds, when to stop) with a named different
  paradigm: e.g. global slack-budgeting instead of greedy worst-path-first; Lagrangian-relaxation / sensitivity-based
  sizing instead of one-cell-at-a-time upsizing; multi-endpoint path-sharing (fix the cell that sits on the most
  violating paths) instead of per-endpoint repair; lookahead or beam search over move sequences instead of first
  improving move; TNS-weighted acceptance instead of WNS-only acceptance; buffer-tree construction with slack-aware
  cost instead of the current fixed recipe. Corner-case guards, API tidying and "recover a rejected runner-up"
  fixes are NOT acceptable.
- **Trigger estimate.** Using the stock repair statistics below (how many resizes / buffers / clones / swaps the
  stock run makes per design), state how many decisions per design your change will alter. If the estimate is
  under ~5 % of the relevant moves on aes and ibex, choose a bigger idea.
- **No retreat.** After a rejection, do not propose a narrower variant of the same idea. Either change paradigm or
  change cluster. Rotate clusters: do not choose the same cluster more than twice in a row.
- **Recombine partial wins.** `near_misses.md` lists rejected candidates that clearly won on some designs, with
  their patch paths. A strong plan may port such a mechanism onto the champion and decide *when* to apply it from
  measurable features (fanout distribution, logic depth, slack histogram, share of endpoints on shared cones).
- **Generalise, do not overfit.** The final code is judged on held-out designs you never see. Never condition on
  design, module, instance or net names or on constants tuned to one benchmark. A candidate that wins big on one
  design but loses on another is rejected (per-design regression limit).
- Worst paths are tagged by structure (deep_logic, high_fanout, slow_slew, io_constrained); `launch_clock` paths are
  register-to-register, not IO paths.
- Be concrete: name files and functions from the cluster dossier; say what decision the algorithm makes today and
  what it should make instead; predict the observable effect in the path report.

Available material (read them; cwd is 09_agent_context):
- 00_BIG_PICTURE.md, algorithms/<cluster>.md, files/*.md, EVAL_CONTRACT.md, clusters.json
- 10_agent_knowledge/{rulebase,lessons,hypotheses_ledger,dead_ends}.md
- 10_agent_knowledge/iterations/*.json and EXPERIENCE.md (durable quantitative experiment memory)
- Latest evaluator feedback (below) and 05_baseline_results/SUMMARY.md

=== Stock repair statistics per design (baseline) ===
- nangate45/gcd: period 0.375 ns, endpoints 72, WNS -0.0250 -> -0.0234, TNS -0.73 -> -0.47, stock moves {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: period 0.738 ns, endpoints 1248, WNS -0.0790 -> -0.0258, TNS -8.12 -> -1.14, stock moves {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}
- nangate45/ibex: period 1.98 ns, endpoints 5565, WNS -0.1925 -> -0.0794, TNS -164.02 -> -65.67, stock moves {'resized': 149, 'pins_swapped': 14, 'cloned': 9}
- nangate45/jpeg: period 1 ns, endpoints 8355, WNS -0.1165 -> -0.0866, TNS -48.30 -> -32.40, stock moves {'resized': 282, 'pins_swapped': 117}
=== Latest evaluator feedback ===
# Feedback for iteration 23 (0023_buffering, cluster buffering)

```
vs champion:
ACCEPT  score=+0.00088
  nangate45/gcd      WNS -0.0218 -> -0.0218 ns  TNS -0.338 -> -0.338 ns  score +0.00000
  nangate45/aes      WNS -0.0234 -> -0.0222 ns  TNS -0.963 -> -0.942 ns  score +0.00088
  nangate45/ibex     WNS -0.0649 -> -0.0552 ns  TNS -28.942 -> -24.601 ns  score +0.00265
  nangate45/jpeg     WNS -0.0853 -> -0.0853 ns  TNS -30.235 -> -30.156 ns  score +0.00000

vs baseline:
ACCEPT  score=+0.00399
  nangate45/gcd      WNS -0.0234 -> -0.0218 ns  TNS -0.475 -> -0.338 ns  score +0.00458
  nangate45/aes      WNS -0.0258 -> -0.0222 ns  TNS -1.141 -> -0.942 ns  score +0.00261
  nangate45/ibex     WNS -0.0794 -> -0.0552 ns  TNS -65.665 -> -24.601 ns  score +0.00799
  nangate45/jpeg     WNS -0.0866 -> -0.0853 ns  TNS -32.403 -> -30.156 ns  score +0.00079
```

[feedback.md](file:///Users/kavyaagrawal/Desktop/Github%20repos%20and%20Projects/VLSI_EDA_Optimisation_BTech_Thesis/06_evolved_results/0023_buffering/feedback.md) has been generated. The evaluation analysis is presented below:

# Feedback for iteration 23 (0023_buffering, cluster buffering)

```
vs champion:
ACCEPT  score=+0.00088
  nangate45/gcd      WNS -0.0218 -> -0.0218 ns  TNS -0.338 -> -0.338 ns  score +0.00000
  nangate45/aes      WNS -0.0234 -> -0.0222 ns  TNS -0.963 -> -0.942 ns  score +0.00088
  nangate45/ibex     WNS -0.0649 -> -0.0552 ns  TNS -28.942 -> -24.601 ns  score +0.00265
  nangate45/jpeg     WNS -0.0853 -> -0.0853 ns  TNS -30.235 -> -30.156 ns  score +0.00000

vs baseline:
ACCEPT  score=+0.00399
  nangate45/gcd      WNS -0.0234 -> -0.0218 ns  TNS -0.475 -> -0.338 ns  score +0.00458
  nangate45/aes      WNS -0.0258 -> -0.0222 ns  TNS -1.141 -> -0.942 ns  score +0.00261
  nangate45/ibex     WNS -0.0794 -> -0.0552 ns  TNS -65.665 -> -24.601 ns  score +0.00799
  nangate45/jpeg     WNS -0.0866 -> -0.0853 ns  TNS -32.403 -> -30.156 ns  score +0.00079
```

---

## 1. Outcome

- **Verdict vs champion:** **ACCEPT** (score **+0.00088**).
- **Verdict vs baseline:** **ACCEPT** (score **+0.00399**).
- **Gates:** PASS (all 6 C++ unit tests and 10 smoke test cases passed).

Deltas are candidate minus comparator; positive values denote improvement. All slack numbers are in nanoseconds (ns).

| Design | Candidate WNS | Candidate TNS | ΔWNS vs champion | ΔTNS vs champion | ΔWNS vs baseline | ΔTNS vs baseline |
|---|---:|---:|---:|---:|---:|---:|
| GCD | -0.0218 | -0.338 | 0.0000 | 0.0000 | +0.0015 | +0.1370 |
| AES | -0.0222 | -0.942 | +0.0013 | +0.0211 | +0.0037 | +0.1986 |
| Ibex | -0.0552 | -24.601 | +0.0097 | +4.3415 | +0.0242 | +41.0648 |
| JPEG | -0.0853 | -30.156 | 0.0000 | +0.0792 | +0.0013 | +2.2475 |

---

## 2. Did the hypothesis do what it predicted?

**Partial confirmation with an unexpected primary beneficiary:**

1. **Activation & Commits:** Unlike candidate `0017` where 0 trees committed, candidate `0023` committed **9 shield buffers** across 3 designs (`evolve_counters.json`):
   - **GCD:** 0 applied (40 ranked, 21 tried, all 21 rejected by WNS floor `shield_rejected_wns=21`). GCD paths have fanouts $\le 8$ across 14 stages; buffer insertion delay directly degraded the tight WNS margin.
   - **AES:** 3 applied (40 ranked, 51 tried, 41 rejected WNS, 6 rejected endpoint guard, 1 rejected TNS).
   - **Ibex:** 2 applied (40 ranked, 21 tried, 9 rejected WNS, 0 rejected endpoint guard, 10 rejected TNS).
   - **JPEG:** 4 applied (40 ranked, 99 tried, 67 rejected WNS, 18 rejected endpoint guard, 10 rejected TNS).

2. **AES Prediction: Confirmed.** WNS gained **+1.28 ps** (-0.0234 $\rightarrow$ -0.0222 ns) and TNS gained **+21.1 ps** (-0.963 $\rightarrow$ -0.942 ns).
   - The former critical endpoints `sa23_sr[0]`, `sa23_sr[5]`, and `sa23_sr[7]` improved by ~1.6–1.7 ps as their common driver `XOR2_X2@_13050_/Z` (fanout 7, slew 61.4 ns) shed side-load capacitance.
   - The new limiting path endpoint became `sa10_sr[3]$_DFF_P_/D` (-0.022153 ns), limited by `OAI33_X1@_19597_/ZN` (slew 75.2 ns).

3. **JPEG Prediction: Refuted on WNS, Confirmed on TNS.**
   - WNS was unchanged at **-0.085302 ns** ($\Delta\text{WNS} = 0.0000\text{ ns}$); TNS improved slightly by **+79.2 ps** (-30.235 $\rightarrow$ -30.156 ns).
   - 4 buffers committed, but 67 alternatives failed WNS and 18 failed the 64-endpoint guard. Sinks on JPEG carry/sum chains have tight relative slack spreads; inserting a single centroid buffer introduced delay that exceeded the driver slew reduction. Crucially, the root launch driver `ddin[8]/Q` was bypassed entirely because sequential drivers were filtered out (`hasSequentials()`).

4. **Ibex: Major Unexpected Win.**
   - Ibex gained **+9.70 ps** in WNS (-0.0649 $\rightarrow$ -0.0552 ns) and **+4.3415 ns** in TNS (-28.942 $\rightarrow$ -24.601 ns, a 15.0% TNS reduction).
   - Committing 2 shield buffers triggered `run_greedy(floor_wns)` with an expanded move cap, which unlocked **79 additional sizing moves** (`bottleneck_kept` jumped from 30 in pass 1 to 109 total).
   - However, the 943-fanout control trunk `AND2_X1@_26153_/ZN` (slew 2.08 ns) was **not** split because its 943 register enable sinks have near-identical arrival times, failing the `margin = 0.3 * (best - worst)` requirement. Upstream data-path load relief drove the gain.

---

## 3. Where the remaining negative slack comes from

The **five globally worst endpoints across all four designs are all in `nangate45/jpeg`**. (Names omit prefix `fdct_zigzag.dct_mod.` and suffix `$_DFFE_PP_/D`).

| # | Endpoint | Slack (ns) | Stages | Max FO | Worst slew | Tags | Dominant drivers | Likely cause, applicable moves, and failure mode |
|---|---|---:|---:|---:|---:|---|---|---|
| 1 | `dct_block_5.dct_unit_4.macu.mult_res[18]` | -0.085302 | 22 | 15 | 36248000.0 | deep_logic, high_fanout, slow_slew | `DFFR_X2@ddin[8]/Q`, `HA_X1@_114238_/S`, `OAI21_X1@_095498_/ZN` | **Cause:** Deep 22-stage carry-save multiplier arithmetic driven by shared launch register `ddin[8]`.<br>**Applicable moves:** Launch register cloning/buffering, coordinated multi-cell sizing.<br>**Why unresolved:** `shieldTolerantLoads` skips sequential drivers (`hasSequentials()`). Narrow slack margins on `_114238_` caused buffer delay to violate WNS or the 64-endpoint guard (67 WNS and 18 guard rejections). |
| 2 | `dct_block_7.dct_unit_4.macu.mult_res[15]` | -0.084674 | 20 | 15 | 40669004.0 | deep_logic, high_fanout, slow_slew | `HA_X1@_115122_/S`, `DFFR_X2@ddin[8]/Q`, `OAI21_X1@_102821_/ZN` | **Cause:** 20-stage adder chain with high launch fanout and severe output slew on `HA_X1`.<br>**Applicable moves:** HA load shielding, launch register cloning, pin-swapping.<br>**Why unresolved:** Single-cell sizing is blocked by upstream capacitance penalties; single-buffer centroid insertion degraded adjacent near-critical paths. |
| 3 | `dct_block_7.dct_unit_2.macu.mult_res[18]` | -0.083632 | 22 | 17 | 39042000.0 | deep_logic, high_fanout, slow_slew | `FA_X1@_109354_/S`, `HA_X1@_115805_/S`, `OAI21_X1@_078902_/ZN` | **Cause:** Deep 22-stage carry/sum chain through non-upsizable `FA_X1` and `HA_X1` cells.<br>**Applicable moves:** Multi-sink load isolation, library cell substitution, pin swapping.<br>**Why unresolved:** FA_X1/HA_X1 lack higher drive cells in Nangate45; single-move centroid buffer insertion failed WNS floor or TNS threshold because FA/HA output pins drive other arithmetic cells with little slack differential. |
| 4 | `dct_block_5.dct_unit_4.macu.mult_res[17]` | -0.083520 | 21 | 15 | 39442000.0 | deep_logic, high_fanout, slow_slew | `OAI221_X1@_095447_/ZN`, `DFFR_X2@ddin[8]/Q`, `HA_X1@_114205_/S` | **Cause:** Weak complex gate (`OAI221_X1`) and HA_X1 loaded by shared launch cone.<br>**Applicable moves:** OAI upsizing coordinated with launch cloning.<br>**Why unresolved:** Upsizing OAI221 increased gate load on upstream HA_X1 stage; buffering was rejected by WNS floor. |
| 5 | `dct_block_2.dct_unit_2.macu.mult_res[16]` | -0.082579 | 22 | 9 | 36248000.0 | deep_logic, high_fanout, slow_slew | `DFFR_X2@ddin[8]/Q`, `HA_X1@_114253_/S`, `FA_X1@_109990_/S` | **Cause:** 22 logic stages through arithmetic adder tree.<br>**Applicable moves:** Arithmetic carry restructuring or coordinated multi-cell sizing.<br>**Why unresolved:** Moderate fanout (9) leaves only 1–2 tolerant sinks; buffer intrinsic delay exceeds the gate delay reduction. |

---

## 4. Regressions

| Design | Endpoint | Reference Slack (ns) | Candidate Slack (ns) | Loss (ps) | Probable Mechanism |
|---|---|---:|---:|---:|---|
| Ibex | `instr_addr_o[24]` | +0.030482 | -0.013004 | 43.49 | **Zero-crossing violation.** `collectViolatingEndpoints` only populates the 64-endpoint guard set with violating endpoints (`slack < 0`). Positive-slack output ports were unmonitored. When post-shield `run_greedy` re-ran, it downsized cells along the path to `instr_addr_o[24]` to recover core register TNS, pushing it negative while remaining above the Ibex WNS floor (-0.0552 ns). |
| Ibex | `instr_addr_o[12]` | +0.128000 | +0.100700 | 27.30 | Unmonitored positive-slack output cone cannibalized by post-shield greedy recovery. |
| Ibex | `data_addr_o[20]` | +0.134574 | +0.114020 | 20.55 | Unmonitored positive-slack output cone cannibalized by post-shield greedy recovery. |
| Ibex | `instr_addr_o[20]` | +0.070905 | +0.050749 | 20.16 | Unmonitored positive-slack output cone cannibalized by post-shield greedy recovery. |
| Ibex | `data_addr_o[31]` | +0.032112 | +0.021622 | 10.49 | Unmonitored positive-slack output cone cannibalized by post-shield greedy recovery. |
| GCD | `resp_msg[8]` | +0.021223 | +0.004490 | 16.73 | Inherited from champion recovery/reclaim cycle (0 shield buffers applied on GCD). |
| GCD | `resp_msg[3]` | +0.025460 | +0.017524 | 7.94 | Inherited from champion recovery/reclaim cycle. |
| GCD | `resp_msg[7]` | -0.003839 | -0.004530 | 0.69 | Inherited from champion recovery/reclaim cycle. |
| JPEG | `dct_block_3.dct_unit_4.macu.mult_res[18]` | -0.080860 | -0.082472 | 1.61 | Centroid buffer insertion on adjacent arithmetic nets increased local capacitive coupling / routing displacement. |
| JPEG | `dct_block_7.dct_unit_4.macu.mult_res[17]` | -0.081906 | -0.082437 | 0.53 | Slack redistribution across shared carry chains from accepted shield moves in unit 4. |
| AES | `sa02_sr[7]$_DFF_P_/D` | -0.021124 | -0.021470 | 0.35 | Minor side-effect of upstream buffer insertion on `AOI221_X1@_13371_`. |

---

## 5. Recommendation for the next iteration

**Recommended Cluster:** `buffering`

1. **Ultra-High Fanout Balanced Tree for Ibex Trunk `_26153_/ZN` (Rank 1):**
   Candidate 0023 left `AND2_X1@_26153_/ZN` (fanout 943, slew 2.08 ns) untouched because 943 register enable sinks have nearly identical slacks, disqualifying them from the relative slack margin check ($\Delta \text{slack} \ge 0.3 \cdot \Delta\text{range}$). Implement a balanced multi-level buffer tree decomposition specifically triggered for nets with fanout $> 100$ (using spatial/bipartition clustering, irrespective of slack spread). Eliminating the 2.08 ns slew on this single trunk will directly attack all top 10 Ibex paths.

2. **Guarding Near-Zero and Low-Positive Endpoints (Rank 2):**
   Eliminate regressions like `instr_addr_o[24]` (+0.0305 ns $\rightarrow$ -0.0130 ns). Extend the guard set in both `shieldTolerantLoads` and `run_greedy` to track all endpoints with `slack < 0.050 ns` (including positive ones), rejecting any trial that decreases an endpoint slack below 0.0 ns.

3. **Launch Register Cloning for JPEG `ddin[8]` (Rank 3):**
   All 5 worst JPEG paths start from `DFFR_X2@ddin[8]$_DFFE_PN0P_/Q` (fanout 15, slew 36.2 ns). Candidate 0023 explicitly filtered out sequential drivers (`hasSequentials()`). Implement launch register cloning or buffering for launch clock-to-q nets driving fanout $> 8$ to relieve the common root bottleneck across all DCT units.

4. **Adaptive Slack Tolerance Threshold for Arithmetic Nets (Rank 4):**
   JPEG arithmetic chains failed 67 WNS checks and 18 guard checks under fixed $k=0.30$. Replace the hardcoded 30% margin with an adaptive threshold based on the candidate buffer's intrinsic delay, allowing 2-sink shielding on nets with fanout 8–16.

**What NOT to try again:**
Do not attempt single-buffer centroid insertion with a relative-slack margin check on ultra-high fanout control nets ($>100$ loads). When sinks share identical arrival times, the relative slack spread is near zero, and a single buffer cannot drive 900+ sinks.

```json
{
  "recommended_cluster": "buffering",
  "dominant_cause": "slow_slew",
  "lesson": "Centroid load shielding with real STA succeeds and commits on AES and Ibex, but ultra-high fanout nets with identical sink slacks require balanced tree decomposition, and unmonitored positive endpoints must be guarded against post-shield recovery regressions.",
  "dead_end": "Single-buffer centroid insertion with a fixed relative-slack margin fails to activate on ultra-high fanout control nets whose sinks share identical arrival times.",
  "good_changes": [
    "src/rsz/src/policy/SetupLegacyPolicy.cc::shieldTolerantLoads: Real STA checkpointing and best-of-3 buffer strength selection committed 9 buffers across AES, Ibex, and JPEG.",
    "src/rsz/src/policy/SetupLegacyPolicy.cc: Re-triggering greedy bottleneck recovery after successful shielding unlocked 79 additional sizing moves on Ibex."
  ],
  "bad_changes": [
    "src/rsz/src/policy/SetupLegacyPolicy.cc: Restricting the 64-endpoint guard set strictly to initial violating endpoints allowed positive-slack output instr_addr_o[24] to regress by 43.5 ps into negative slack.",
    "src/rsz/src/policy/SetupLegacyPolicy.cc: Skipping sequential drivers left the shared launch register ddin[8]/Q unbuffered across all 5 worst JPEG paths."
  ],
  "files_to_revisit": [
    "src/rsz/src/policy/SetupLegacyPolicy.cc",
    "src/rsz/src/policy/SetupLegacyPolicy.hh"
  ],
  "files_to_avoid": [
    "src/rsz/src/RepairHold.cc"
  ]
}
```

=== Knowledge ===
--- dead_ends.md ---
# Dead ends

Ideas that were tried and failed, with the reason. Check before proposing something similar.

## iteration 3 (sizing)

Repeating the incompatible API rename without migrating callers will fail gates before timing evaluation.

## iteration 4 (sizing)

Repeating the same gate-failing absolute-gain selector without resolving its selection contract cannot produce evaluable timing evidence.

## iteration 5 (sizing)

Do not repeat feasible-runner-up sizing selection without measured recovery opportunities and attributable endpoint gains.

## iteration 6 (buffering)

Do not repeat fanout eligibility expansion without retained-driver attribution and post-legalization collateral checks.

## iteration 7 (buffering)

Do not repeat prediction-only prefix replacement without attributing retained splits and verifying post-legalization collateral.

## iteration 8 (setup_strategy)

Do not repeat uncapped exhaustive journaled search with graph-wide electrical scans and one winner per pass without execution counters and final-placement validation.

## iteration 9 (setup_strategy)

Applying load_delay*(1+share) broadly while keeping acceptance and generators stock does not preserve the move mix or protect QoR.

## iteration 10 (sizing)

Repeating capped input-capacitance penalty tuning within unchanged stock eligibility does not address the measured Ibex and JPEG bottlenecks.

## iteration 11 (buffering)

Do not repeat global endpoint reordering or promote uninstrumented root-only V reranking as a substitute for three-dimensional Pareto retention.

## iteration 12 (setup_strategy)

Do not repeat the combined rolling 1 ps guard, violator-weighted acceptance, and 2x TNS-loss veto as a global threshold-tuning experiment.

## iteration 13 (setup_strategy)

Do not reintroduce shared-cone/TNS ranking inside the stock greedy loop: iterations 8, 9 and 12 traded Ibex gains for AES/gcd/JPEG WNS losses.

## iteration 14 (sizing)

Do not repeat default-slew four-stage master-only DP before fallback recovery under only a fixed stock-WNS floor; JPEG rejected 49 of 75 DP trials for WNS and retained the same 34 total recovery moves.

## iteration 15 (buffering)

Do not repeat greedy-loop cut reranking with a first-order RC model and one lowest-drive buffer at the driver location.

## iteration 16 (setup_strategy)

Do not repeat the bundled lambda-sum recovery replacement with only higher price growth or larger search budgets.

## iteration 17 (buffering)

The current maximum-four-group lumped-RC prefilter produced zero applied trees and zero gain versus champion.

## iteration 18 (buffering)

Do not repeat same-strength critical-fraction clone rotation without isolated atomic evaluation and verified data-path targeting.

## iteration 19 (setup_strategy)

Do not replace champion greedy recovery with a fixed top-eight beam that regenerates moves during replay and cannot resize its dominant FA_X1/HA_X1 seeds.

## iteration 23 (buffering)

Single-buffer centroid insertion with a fixed relative-slack margin fails to activate on ultra-high fanout control nets whose sinks share identical arrival times.


--- lessons.md ---
# Lessons

Appended by the planner after each iteration. Newest at the bottom.

## iteration 3 (sizing)

Candidate 0003 produced no timing evidence because the upsizeCell-to-upsizeCells API change broke test compilation, and all ten smoke logs failed during helper initialization.

## iteration 4 (sizing)

Absolute stage-gain ranking changed rising-edge replacement selection and failed unit gates before any benchmark timing benefit could be measured.

## iteration 5 (sizing)

Moving upstream max-capacitance feasibility into sizing selection preserved compatibility but produced zero incremental tier-A timing benefit.

## iteration 6 (buffering)

High-fanout eligibility reduced Ibex TNS by 3.52% but failed promotion because AES regressed and retained repairs on the intended drivers were not established.

## iteration 7 (buffering)

Capacitance-aware prefix selection with predicted moved-load safety regressed AES WNS by 5.341 ps and TNS by 0.984591 ns, so split retention requires measured affected-endpoint checks after legalization.

## iteration 8 (setup_strategy)

Shared-cone repair coincided with a 57.554 ns Ibex TNS gain, but uninstrumented local monotonic trials did not establish final-placement safety or runtime feasibility.

## iteration 9 (setup_strategy)

Shared-criticality ranking reduced Ibex TNS magnitude by 52.28% but changed repair trajectories enough to worsen AES and JPEG, so sharing needs bounded influence and evidence of structural concentration.

## iteration 10 (sizing)

Neighbour weighting activated on 5078 of 5086 size selections but changed only 23 choices, improving AES TNS by 0.007183 ns without WNS gain; prioritize shared-net topology repair.

## iteration 11 (buffering)

Root-only sink-violation reranking left Ibex unchanged and traded a 0.047038 ns JPEG TNS gain for a 0.150839 ns AES loss; verify activation and actual endpoint TNS before testing V-aware Pareto retention.

## iteration 12 (setup_strategy)

TNS-aware pass promotion improved Ibex TNS by 11.627 ns, but rolling checkpoint guards and stock-pass vetoes worsened WNS on every design and failed to protect AES.

## iteration 13 (setup_strategy)

A separate journaled TNS recovery phase with a fixed stock-WNS floor improved WNS on all four designs and reduced Ibex TNS by 32.39%, while still permitting individual endpoint regressions.

## iteration 14 (sizing)

Joint sizing under a fixed stock-WNS floor displaced recovery moves and improved Ibex TNS by 21.20% versus champion while surrendering 5.205 ps of Ibex WNS and 1.289 ps of JPEG WNS.

## iteration 8 (setup_strategy), measured later with a long timeout
The iteration-8 candidate (setup policy rewrite) gave the largest TNS gains seen so far: ibex TNS -65.7 -> -8.1 ns (-88%), jpeg -32.4 -> -24.4 ns (-25%), gcd also better, but aes WNS worse and repair time grew 15-115x (jpeg 36 s -> 69 min, beyond the 10-min evaluation cap). Promising direction: keep its aggressive TNS recovery but bound its effort (iteration/time budget, or only on endpoints sharing bottleneck cells) so it fits the cap and does not degrade WNS.

## iteration 15 (buffering)

Immediate-sink model-ranked SplitLoad cuts inside the stock loop regressed champion-relative score; test downstream-weighted cuts in an isolated measured phase with a monotonic WNS floor.

## iteration 16 (setup_strategy)

Multiplicative endpoint prices retained Ibex's shared-driver bias and worsened TNS magnitude by 28.53% versus champion; isolate cone diversity and structural move coverage before retuning prices.

## iteration 17 (buffering)

Zero applied trees and unchanged fanout 943 mean candidate 0017 did not test timing-driven load isolation; establish activation and measure feasible journaled variants before tuning the heuristic.

## iteration 18 (buffering)

Iteration 18 lost to champion because visit-dependent single-replica cloning did not implement the proposed atomic search, while Ibex's 943-load attributed driver belongs to the launch clock path rather than the data chain.

## iteration 19 (setup_strategy)

Measured depth-2 recovery improved JPEG baseline TNS by 0.525 ns but lost champion recovery because AES generated no trials and Ibex failed replay.

## iteration 23 (buffering)

Centroid load shielding with real STA succeeds and commits on AES and Ibex, but ultra-high fanout nets with identical sink slacks require balanced tree decomposition, and unmonitored positive endpoints must be guarded against post-shield recovery regressions.


--- near_misses.md ---
# Near misses (rejected overall, but won on some designs)

Candidates here improved at least one design versus the champion of their time. Their patches are
available to borrow mechanisms from; gate any borrowed behaviour by measurable netlist/timing features,
never by design names.

## iteration 9 (setup_strategy): Rank repair targets by slack-weighted count of violating endpoints sharing each driver (multi-endpoint path-sharing) ins
- per design vs champion: gcd -23.2e-4, aes -102.5e-4, ibex +49.8e-4, jpeg -34.4e-4
- won on: ibex
- patch: `/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0009_setup_strategy/candidate.patch`

## iteration 21 (sizing): Global TILOS-style sensitivity sizing with Lagrangian endpoint weights, slew-propagation and upstream-cap terms, as a me
- per design vs champion: gcd +8.9e-4, aes +1.1e-4, ibex +19.0e-4, jpeg -14.2e-4
- won on: gcd, ibex
- patch: `/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0021_sizing/candidate.patch`


--- rulebase.md ---
ouch OpenSTA, odb, dbSta or other modules.
- The resizer must keep the design logically equivalent: no change to the netlist function, only sizing,
  buffering (insert/remove), cloning, pin swapping on commutative pins and VT swaps.
- Any move must keep the placement legalizable (`detailed_placement` must succeed) and must not create DRV
  violations beyond the reference.
- No non-determinism: no unordered iteration over pointer-keyed containers that changes results, no
  wall-clock-dependent decisions, no threads whose scheduling changes the outcome.
- Do not spend the iteration on runtime micro-optimisation or data-structure refactoring; the objective is
  WNS/TNS after `repair_timing`, judged by the evaluator.

## Method
- One hypothesis per iteration, written down before coding: problem -> current heuristic -> new approach ->
  why WNS/TNS should improve -> risks -> how we will see it in the path report.
- Prefer changes to *what* the algorithm decides (ordering, selection, acceptance, search strategy, cost
  model) over changes to *how fast* it does it.
- Read the evaluator's worst-path attribution before choosing a cluster; attack the dominant cause.

## proposed by planner, iteration 4

Treat gate-failed candidates as timing-unverified, preserve helper API compatibility, and require smoke logs to demonstrate successful initialization and repair execution before timing interpretation.

## proposed by planner, iteration 5

For feasibility-fallback hypotheses, measure rejected winners and profitable feasible alternatives; zero benchmark opportunities falsifies applicability without justifying relaxed safety checks.

## proposed by planner, iteration 6

Before using path maximum-fanout or worst-slew tags to justify data-net repair, locate the attributed driver relative to launch CK/Q and capture D.

## proposed by planner, iteration 7

For partition-search experiments, report opportunities reached, partitions selected, and finally retained topology; distinguish immediate-load slack proxies from endpoint TNS.

## proposed by planner, iteration 8

For measured move comparisons, verify identical restored checkpoints and regenerated STA targets; report trial, endpoint-retained, and final post-legalization gains separately.

## proposed by planner, iteration 9

Every candidate must print RSZ_EVOLVE counters showing how often the new decision differed from stock; candidates adding per-move trials must report per-phase runtime and finish JPEG within the timeout.

## proposed by planner, iteration 10

Sizing-selection changes must reduce to the stock ranking when no neighbouring arc violates, so unit-test master contracts stay intact, and must print the fraction of selections that differ from stock.

## proposed by planner, iteration 11

Multi-objective selection changes must use a WNS tolerance band whose width is printed, and must reduce exactly to stock when at most one objective term is active.

## proposed by planner, iteration 12

Acceptance-rule changes must print evaluated/flipped_to_accept/flipped_to_reject counts and the summed predicted dTNS of flipped moves, and must leave target ranking and generators stock so the effect can be attributed.

## proposed by planner, iteration 13

Once in-loop changes have perturbed stock trajectories in two or more iterations, prefer post-stock phases with an absolute (non-rolling) WNS floor anchored to the stock final state, and print the floor value and per-phase kept/rejected counts.

## proposed by planner, iteration 14

New move generators should first be introduced only inside the post-stock recovery phase, with stock-phase move counts printed to prove the stock trajectory is byte-identical.

## proposed by planner, iteration 15

Topology-changing moves (split/clone/buffer) must be accepted only on measured STA under a dual WNS floor max(stock-final, last-commit) and must print predicted vs measured dTNS per committed move.

## proposed by planner, iteration 16

Post-stock recovery phases must use a ratcheting WNS floor (never below the best committed recovery WNS) and print lr/bottleneck counters showing how often target ranking differs from the champion's static ranking.

## proposed by planner, iteration 17

Structural tree rebuilds must print per-net fanout before/after and predicted vs measured dTNS, and must guard every endpoint whose pre-move slack is above -1 ps against falling below -1 ps, not only global WNS.

## proposed by planner, iteration 18

A structural-move hypothesis is untested unless RSZ_EVOLVE counters show at least one committed application on the named target net; zero-application runs must be logged as infrastructure, not as evidence against the idea.

## proposed by planner, iteration 19

Recovery-phase target ranking must exclude clock-network pins (vertices before launch CK->Q) and print clock_stages_excluded; any comparison of alternatives must restore one identical checkpoint and print evaluated/committed counts per alternative type.

## proposed by planner, iteration 20

Post-stock phases added after champion recovery must call the champion recovery unchanged first and print its kept counts, so any later phase is measured against an identical champion state.

## proposed by planner, iteration 21

Sizing-cost changes must use the propagated input slew rather than default slew, and must print per-batch predicted vs measured dTNS and how many committed moves resize cells that drive non-upsizable masters.

## proposed by planner, iteration 22

Batched measured phases must report moves committed from rejected batches and moves dropped from accepted batches, and must guard every critical-set endpoint (within 3 ps of WNS) individually, not only global WNS.

## proposed by planner, iteration 23

Load-isolation moves must print per-committed-net driver master, fanout before/after and driver output slew before/after, and must target only drivers on data paths with no faster equivalent master or a rejected sizing attempt.

=== Ledger (last entries) ===

| iter | cluster | hypothesis (short) | verdict | score vs champion | note |
|---|---|---|---|---|---|
| 2 | setup_strategy | You've hit your 5-hour limit · resets 7:50am (Asia/Calcutta) | rejected | +0.00000 | score +0.00000 below required gain +0.00200 |
| 3 | sizing | Delay-gain driven multi-candidate gate sizing to eliminate critical-path slew degradation | rejected | +0.00000 | gates failed: //src/rsz/test:TestInsertBuffer=FAILED; //src/rsz/test:TestNestedJournal=FAILED; //src/rsz/test:TestPreChe |
| 4 | sizing | Isolate absolute delay-gain ranking with API-compatible single-candidate sizing | rejected | +0.00000 | gates failed: //src/rsz/test:TestResizer=FAILED; //src/rsz/test:cpp_tests=FAILED |
| 5 | sizing | Recover suppressed sizing moves with cost-ranked feasible replacement selection | rejected | +0.00000 | score +0.00000 below required gain +0.00200 |
| 6 | buffering | Enable shared-critical-data rebuffering beyond the blanket fanout cutoff | rejected | -0.00039 | score -0.00039 below required gain +0.00200 |
| 7 | buffering | Choose split-load partitions by branch slack budgets instead of half the sink count | rejected | -0.00156 | score -0.00156 below required gain +0.00200 |
| 8 | setup_strategy | Select LEGACY path repairs by journaled measured WNS/TNS gain | rejected | +0.00063 | nangate45/jpeg: candidate evaluation failed (timeout); score +0.00063 below required gain +0.00200; instrumentation miss |
| 9 | setup_strategy | Rank repair targets by slack-weighted count of violating endpoints sharing each driver (multi-endpoint path-sharing) instead of per-path loa | rejected | -0.00276 | score -0.00276 below required gain +0.00200 |
| 10 | sizing | Criticality-weighted (Lagrangian-style) cell selection that charges upstream and side-load delay by their violation weight | rejected | +0.00000 | score +0.00000 below required gain +0.00200 |
| 11 | buffering | TNS-aware van Ginneken: carry per-option total sink violation and choose the lowest-TNS tree among those within epsilon of the best worst-si | rejected | -0.00004 | score -0.00004 below required gain +0.00200; instrumentation missing: no RSZ_EVOLVE counter lines printed, cannot tell i |
| 12 | setup_strategy | TNS-weighted lexicographic acceptance (WNS guard band + design TNS gain) replacing endpoint-only slack acceptance in the LEGACY repair loop | rejected | -0.00493 | score -0.00493 below required gain +0.00200 |
| 13 | setup_strategy | Two-phase repair: unchanged stock LEGACY loop, then a bottleneck-driven TNS-recovery phase with a hard post-stock WNS floor | accepted | +0.00206 |  |
| 14 | sizing | Joint path-window sizing by dynamic programming as a compound move inside the post-stock TNS-recovery phase | rejected | -0.00038 | score -0.00038 below required gain +0.00200 |
| 15 | buffering | TNS-weighted critical-sink isolation with measured cut-point search on shared bottleneck nets, inside the post-stock recovery phase | rejected | -0.00064 | score -0.00064 below required gain +0.00200 |
| 16 | setup_strategy | Lagrangian endpoint pricing with best-of-k measured moves and a ratcheting WNS floor in the post-stock TNS-recovery phase | rejected | -0.00014 | score -0.00014 below required gain +0.00200 |
| 17 | buffering | Required-time-ordered (LT-tree) fanout tree synthesis for shared high-fanout drivers as a measured move in the post-stock recovery phase | rejected | +0.00000 | score +0.00000 below required gain +0.00200 |
| 18 | buffering | Measured best-of-k criticality-partitioned gate cloning (critical-sink replica + stock van Ginneken on tolerant sinks) for shared high-fanou | rejected | -0.00024 | score -0.00024 below required gain +0.00200 |
| 19 | setup_strategy | Measured depth-2 beam search over coupled sizing sequences on data-path-only bottleneck stages, with ratcheting WNS floor and per-endpoint g | rejected | -0.00145 | score -0.00145 below required gain +0.00200 |
| 20 | setup_strategy | Iterated Local Search: champion greedy recovery alternated with measured batch slack-reclamation (downsizing positive-slack side loads of vi | accepted | +0.00105 |  |
| 21 | sizing | Global TILOS-style sensitivity sizing with Lagrangian endpoint weights, slew-propagation and upstream-cap terms, as a measured batch phase a | rejected | +0.00037 | nangate45/jpeg: regresses -0.00142 vs reference (limit -0.0005); trade-offs that win on one design and lose on another t |
| 22 | setup_strategy | Adaptive group-testing (delta-debugging) acceptance with critical-set Pareto guard for post-recovery sensitivity batches | rejected | -0.00000 | score -0.00000 below required gain +0.00030 |
| 23 | buffering | Measured critical-sink load shielding (buffer the tolerant side sinks) for non-upsizable drivers as a third ILS move after champion recovery | accepted | +0.00088 |  |
=== Durable cross-iteration experience ===
# Durable cross-iteration memory
All 23 records remain on disk. 21 are valid code experiments; 3 were accepted. Records marked infrastructure/no-code are not evidence about heuristic quality.

## Cluster portfolio
- buffering: 7 valid experiments, 1 accepted, best score +0.00088
- setup_strategy: 8 valid experiments, 2 accepted, best score +0.00206
- sizing: 6 valid experiments, 0 accepted, best score +0.00037

## Complete compact history
- #1 [infra/no-code] crashed : score +0.00000; files none; Error: [('/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/champion/rsz/test/save_defok', '/Users/kavyaagrawal/Desktop/G
- #2 [infra/no-code] rejected setup_strategy: score +0.00000; files none; You've hit your 5-hour limit · resets 7:50am (Asia/Calcutta)
- #3 [valid] rejected sizing: score +0.00000; files src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/move/SizeUpCandidate.hh, HYPOTHESIS.md; Delay-gain driven multi-candidate gate sizing to eliminate critical-path slew degradation
- #4 [valid] rejected sizing: score +0.00000; files src/move/SizeUpGenerator.cc, HYPOTHESIS.md; Isolate absolute delay-gain ranking with API-compatible single-candidate sizing
- #5 [valid] rejected sizing: score +0.00000; files src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, HYPOTHESIS.md; Recover suppressed sizing moves with cost-ranked feasible replacement selection
- #6 [valid] rejected buffering: score -0.00039; files src/move/BufferGenerator.cc, src/move/BufferGenerator.hh, HYPOTHESIS.md; Enable shared-critical-data rebuffering beyond the blanket fanout cutoff
- #7 [valid] rejected buffering: score -0.00156; files src/move/SplitLoadGenerator.cc, HYPOTHESIS.md; Choose split-load partitions by branch slack budgets instead of half the sink count
- #8 [valid] rejected setup_strategy: score +0.00063; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md; Select LEGACY path repairs by journaled measured WNS/TNS gain
- #9 [valid] rejected setup_strategy: score -0.00276; files src/policy/SetupLegacyBase.cc, src/policy/SetupLegacyBase.hh, src/Optimizer.cc, HYPOTHESIS.md; Rank repair targets by slack-weighted count of violating endpoints sharing each driver (multi-endpoint path-sharing) instead of per-path load delay
- #10 [valid] rejected sizing: score +0.00000; files src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, HYPOTHESIS.md; Criticality-weighted (Lagrangian-style) cell selection that charges upstream and side-load delay by their violation weight
- #11 [valid] rejected buffering: score -0.00004; files src/Rebuffer.cc, src/Rebuffer.hh, src/move/RebufferMtGenerator.cc, HYPOTHESIS.md; TNS-aware van Ginneken: carry per-option total sink violation and choose the lowest-TNS tree among those within epsilon of the best worst-sink slack
- #12 [valid] rejected setup_strategy: score -0.00493; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/policy/SetupLegacyBase.hh, HYPOTHESIS.md; TNS-weighted lexicographic acceptance (WNS guard band + design TNS gain) replacing endpoint-only slack acceptance in the LEGACY repair loop
- #13 [valid] accepted setup_strategy: score +0.00206; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md; Two-phase repair: unchanged stock LEGACY loop, then a bottleneck-driven TNS-recovery phase with a hard post-stock WNS floor
- #14 [valid] rejected sizing: score -0.00038; files src/policy/SetupLegacyPolicy.cc, HYPOTHESIS.md; Joint path-window sizing by dynamic programming as a compound move inside the post-stock TNS-recovery phase
- #15 [valid] rejected buffering: score -0.00064; files src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, HYPOTHESIS.md; TNS-weighted critical-sink isolation with measured cut-point search on shared bottleneck nets, inside the post-stock recovery phase
- #16 [valid] rejected setup_strategy: score -0.00014; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md; Lagrangian endpoint pricing with best-of-k measured moves and a ratcheting WNS floor in the post-stock TNS-recovery phase
- #17 [valid] rejected buffering: score +0.00000; files src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/SplitLoadCandidate.cc, src/move/SplitLoadCandidate.hh, HYPOTHESIS.md; Required-time-ordered (LT-tree) fanout tree synthesis for shared high-fanout drivers as a measured move in the post-stock recovery phase
- #18 [valid] rejected buffering: score -0.00024; files src/move/CloneGenerator.cc, src/move/CloneGenerator.hh, HYPOTHESIS.md; Measured best-of-k criticality-partitioned gate cloning (critical-sink replica + stock van Ginneken on tolerant sinks) for shared high-fanout drivers in the post-stock recovery pha
- #19 [valid] rejected setup_strategy: score -0.00145; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md; Measured depth-2 beam search over coupled sizing sequences on data-path-only bottleneck stages, with ratcheting WNS floor and per-endpoint guard, in the post-stock recovery phase
- #20 [valid] accepted setup_strategy: score +0.00105; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md; Iterated Local Search: champion greedy recovery alternated with measured batch slack-reclamation (downsizing positive-slack side loads of violating nets) under a champion-anchored 
- #21 [valid] rejected sizing: score +0.00037; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md; Global TILOS-style sensitivity sizing with Lagrangian endpoint weights, slew-propagation and upstream-cap terms, as a measured batch phase after champion recovery
- #22 [valid] rejected setup_strategy: score -0.00000; files src/policy/SetupLegacyPolicy.cc; Adaptive group-testing (delta-debugging) acceptance with critical-set Pareto guard for post-recovery sensitivity batches
- #23 [valid] accepted buffering: score +0.00088; files src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md; Measured critical-sink load shielding (buffer the tolerant side sinks) for non-upsizable drivers as a third ILS move after champion recovery

## File outcome history
- HYPOTHESIS.md: 20 tries, 3 accepted, best +0.00206
- src/policy/SetupLegacyPolicy.cc: 10 tries, 3 accepted, best +0.00206
- src/policy/SetupLegacyPolicy.hh: 8 tries, 3 accepted, best +0.00206
- src/move/SizeUpGenerator.cc: 4 tries, 0 accepted, best +0.00000
- src/move/SizeUpGenerator.hh: 3 tries, 0 accepted, best +0.00000
- src/move/SizeUpCandidate.hh: 1 tries, 0 accepted, best +0.00000
- src/move/SplitLoadGenerator.cc: 3 tries, 0 accepted, best +0.00000
- src/move/SplitLoadGenerator.hh: 2 tries, 0 accepted, best +0.00000
- src/move/SplitLoadCandidate.cc: 1 tries, 0 accepted, best +0.00000
- src/move/SplitLoadCandidate.hh: 1 tries, 0 accepted, best +0.00000
- src/Rebuffer.cc: 1 tries, 0 accepted, best -0.00004
- src/Rebuffer.hh: 1 tries, 0 accepted, best -0.00004
- src/move/RebufferMtGenerator.cc: 1 tries, 0 accepted, best -0.00004
- src/move/CloneGenerator.cc: 1 tries, 0 accepted, best -0.00024
- src/move/CloneGenerator.hh: 1 tries, 0 accepted, best -0.00024
- src/move/BufferGenerator.cc: 1 tries, 0 accepted, best -0.00039
- src/move/BufferGenerator.hh: 1 tries, 0 accepted, best -0.00039
- src/policy/SetupLegacyBase.cc: 1 tries, 0 accepted, best -0.00276
- src/policy/SetupLegacyBase.hh: 2 tries, 0 accepted, best -0.00276
- src/Optimizer.cc: 1 tries, 0 accepted, best -0.00276

## Detailed most recent 8 records
## Iteration 16: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Lagrangian endpoint pricing with best-of-k measured moves and a ratcheting WNS floor in the post-stock TNS-recovery phase
- **Score:** vs champion -0.00014; vs baseline +0.00192
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +338/-17 lines
- **Verdict reasons:** score -0.00014 below required gain +0.00200
- **nangate45/gcd: score +0.00014; WNS -0.0222->-0.0222 ns (d -0.0000); TNS -0.342->-0.335 ns (d +0.007)**
- **nangate45/aes: score -0.00005; WNS -0.0241->-0.0242 ns (d -0.0001); TNS -0.999->-1.019 ns (d -0.020)**
- **nangate45/ibex: score -0.00067; WNS -0.0742->-0.0746 ns (d -0.0004); TNS -44.399->-57.068 ns (d -12.668)**
- **nangate45/jpeg: score +0.00003; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-30.637 ns (d +0.513)**
- **Dominant cause:** high_fanout
- **Lesson:** Multiplicative endpoint prices retained Ibex's shared-driver bias and worsened TNS magnitude by 28.53% versus champion; isolate cone diversity and structural move coverage before retuning prices.
- **Dead end:** Do not repeat the bundled lambda-sum recovery replacement with only higher price growth or larger search budgets.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: measured alternatives selected later moves on 17 of 57 JPEG commits; JPEG TNS improved 0.513403 ns versus champion, although causal contribution is not isolated., src/rsz/src/policy/SetupLegacyPolicy.cc: six-round/600-trial bounds completed all four measured runs.
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: lambda-sum ranking over 400 paths and 50 drivers changed Ibex ordering in only one of six rounds., src/rsz/src/policy/SetupLegacyPolicy.cc: fixed 16-endpoint veto excludes most endpoints and initially nonviolating outputs., src/rsz/src/policy/SetupLegacyPolicy.cc: best-of-three move types does not ensure clone/split/buffer coverage.
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/CloneGenerator.cc, src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/BufferGenerator.cc, src/rsz/src/move/SizeUpGenerator.cc
- **Files to avoid:** src/sta/, src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/Optimizer.cc

## Iteration 17: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Required-time-ordered (LT-tree) fanout tree synthesis for shared high-fanout drivers as a measured move in the post-stock recovery phase
- **Score:** vs champion +0.00000; vs baseline +0.00206
- **Files planned:** src/Rebuffer.cc, src/Rebuffer.hh, src/move/BufferGenerator.cc, src/move/BufferGenerator.hh, src/policy/SetupLegacyPolicy.cc
- **Files changed:** src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/SplitLoadCandidate.cc, src/move/SplitLoadCandidate.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +404/-19 lines
- **Verdict reasons:** score +0.00000 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.0222->-0.0222 ns (d +0.0000); TNS -0.342->-0.342 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0241->-0.0241 ns (d +0.0000); TNS -0.999->-0.999 ns (d +0.000)**
- **nangate45/ibex: score +0.00000; WNS -0.0742->-0.0742 ns (d +0.0000); TNS -44.399->-44.399 ns (d +0.000)**
- **nangate45/jpeg: score +0.00000; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-31.151 ns (d +0.000)**
- **Dominant cause:** high_fanout
- **Lesson:** Zero applied trees and unchanged fanout 943 mean candidate 0017 did not test timing-driven load isolation; establish activation and measure feasible journaled variants before tuning the heuristic.
- **Dead end:** The current maximum-four-group lumped-RC prefilter produced zero applied trees and zero gain versus champion.
- **Recommended next cluster:** buffering
- **Good changes:** Inherited src/rsz/src/policy/SetupLegacyPolicy.cc::runTnsRecovery retained 17/22/30/34 moves across GCD/AES/Ibex/JPEG; no new 0017 mechanism demonstrated benefit.
- **Bad changes:** src/rsz/src/move/SplitLoadGenerator.cc screens 16 modeled variants but returns at most one and produced zero applied trees., src/rsz/src/move/SplitLoadCandidate.cc::applyFanoutTree does not resize the original driver., The shared generator lacks recovery-only gating, and recovery lacks the promised ratcheting WNS floor and near-zero endpoint guard.
- **Files to revisit:** src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/SplitLoadCandidate.cc, src/rsz/src/move/SplitLoadCandidate.hh, src/rsz/src/policy/SetupLegacyPolicy.cc
- **Files to avoid:** src/rsz/src/RepairHold.cc

## Iteration 18: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Measured best-of-k criticality-partitioned gate cloning (critical-sink replica + stock van Ginneken on tolerant sinks) for shared high-fanout drivers in the post-stock recovery phase
- **Score:** vs champion -0.00024; vs baseline +0.00182
- **Files planned:** src/move/CloneGenerator.cc, src/move/CloneGenerator.hh, src/move/CloneCandidate.cc, src/move/CloneCandidate.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/move/CloneGenerator.cc, src/move/CloneGenerator.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +108/-24 lines
- **Verdict reasons:** score -0.00024 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.0222->-0.0222 ns (d +0.0000); TNS -0.342->-0.342 ns (d +0.000)**
- **nangate45/aes: score -0.00013; WNS -0.0241->-0.0242 ns (d -0.0001); TNS -0.999->-1.179 ns (d -0.181)**
- **nangate45/ibex: score -0.00080; WNS -0.0742->-0.0773 ns (d -0.0030); TNS -44.399->-45.290 ns (d -0.891)**
- **nangate45/jpeg: score -0.00001; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-31.242 ns (d -0.091)**
- **Dominant cause:** deep_logic
- **Lesson:** Iteration 18 lost to champion because visit-dependent single-replica cloning did not implement the proposed atomic search, while Ibex's 943-load attributed driver belongs to the launch clock path rather than the data chain.
- **Dead end:** Do not repeat same-strength critical-fraction clone rotation without isolated atomic evaluation and verified data-path targeting.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: journaled STA evaluates measured WNS and TNS, but its benefit is inherited and does not establish a gain from iteration 18, src/rsz/src/move/CloneGenerator.cc: counters establish variant generation, though they do not measure committed moves
- **Bad changes:** src/rsz/src/move/CloneGenerator.cc: shared visit-dependent state changes clone proposals outside an explicit recovery-only search, src/rsz/src/move/CloneGenerator.cc: same-strength single-replica fractions omit upsizing, multiway splitting and tolerant-net rebuffering, src/rsz/src/policy/SetupLegacyPolicy.cc: fixed WNS floor and aggregate-TNS acceptance omit the proposed endpoint guard and best-variant comparison
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/CloneGenerator.cc, src/rsz/src/move/CloneGenerator.hh, src/rsz/src/move/CloneCandidate.cc, src/rsz/src/Rebuffer.cc
- **Files to avoid:** src/rsz/src/SkewBudget.cc, src/rsz/src/RepairDesign.cc

## Iteration 19: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Measured depth-2 beam search over coupled sizing sequences on data-path-only bottleneck stages, with ratcheting WNS floor and per-endpoint guard, in the post-stock recovery phase
- **Score:** vs champion -0.00145; vs baseline +0.00061
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +332/-16 lines
- **Verdict reasons:** score -0.00145 below required gain +0.00200
- **nangate45/gcd: score -0.00159; WNS -0.0222->-0.0229 ns (d -0.0007); TNS -0.342->-0.378 ns (d -0.036)**
- **nangate45/aes: score -0.00124; WNS -0.0241->-0.0258 ns (d -0.0017); TNS -0.999->-1.141 ns (d -0.142)**
- **nangate45/ibex: score -0.00227; WNS -0.0742->-0.0794 ns (d -0.0052); TNS -44.399->-65.665 ns (d -21.266)**
- **nangate45/jpeg: score -0.00070; WNS -0.0853->-0.0866 ns (d -0.0013); TNS -31.151->-31.878 ns (d -0.728)**
- **Dominant cause:** deep_logic
- **Lesson:** Measured depth-2 recovery improved JPEG baseline TNS by 0.525 ns but lost champion recovery because AES generated no trials and Ibex failed replay.
- **Dead end:** Do not replace champion greedy recovery with a fixed top-eight beam that regenerates moves during replay and cannot resize its dominant FA_X1/HA_X1 seeds.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: measured pair evaluation committed one JPEG pair with unchanged baseline WNS, src/rsz/src/policy/SetupLegacyPolicy.cc: measured single-move recovery improved GCD baseline TNS by 0.097 ns
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: runTnsRecovery bypasses champion runGreedyTnsRecovery, src/rsz/src/policy/SetupLegacyPolicy.cc: Cand stores pin names and exclusions rather than exact replayable operations, src/rsz/src/policy/SetupLegacyPolicy.cc: fixed top-eight seed selection produced zero AES trials, src/rsz/src/policy/SetupLegacyPolicy.cc: endpoint protection omits endpoints initially above +50 ps
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/policy/SetupLegacyPolicy.hh, src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/MoveCommitter.cc, src/rsz/src/move/SizeUpGenerator.cc

## Iteration 20: accepted · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Iterated Local Search: champion greedy recovery alternated with measured batch slack-reclamation (downsizing positive-slack side loads of violating nets) under a champion-anchored ratcheting WNS floor
- **Score:** vs champion +0.00105; vs baseline +0.00311
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +375/-23 lines
- **nangate45/gcd: score +0.00059; WNS -0.0222->-0.0218 ns (d +0.0004); TNS -0.342->-0.338 ns (d +0.004)**
- **nangate45/aes: score +0.00049; WNS -0.0241->-0.0234 ns (d +0.0007); TNS -0.999->-0.963 ns (d +0.035)**
- **nangate45/ibex: score +0.00307; WNS -0.0742->-0.0649 ns (d +0.0094); TNS -44.399->-28.942 ns (d +15.457)**
- **nangate45/jpeg: score +0.00005; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-30.235 ns (d +0.916)**

## Iteration 21: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Global TILOS-style sensitivity sizing with Lagrangian endpoint weights, slew-propagation and upstream-cap terms, as a measured batch phase after champion recovery
- **Score:** vs champion +0.00037; vs baseline +0.00348
- **Files planned:** src/LRSubproblem.cc, src/LRSubproblem.hh, src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +287/-25 lines
- **Verdict reasons:** nangate45/jpeg: regresses -0.00142 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
- **nangate45/gcd: score +0.00089; WNS -0.0218->-0.0214 ns (d +0.0004); TNS -0.338->-0.320 ns (d +0.018)**
- **nangate45/aes: score +0.00011; WNS -0.0234->-0.0234 ns (d -0.0000); TNS -0.963->-0.760 ns (d +0.204)**
- **nangate45/ibex: score +0.00190; WNS -0.0649->-0.0594 ns (d +0.0055); TNS -28.942->-17.514 ns (d +11.428)**
- **nangate45/jpeg: score -0.00142; WNS -0.0853->-0.0882 ns (d -0.0029); TNS -30.235->-29.297 ns (d +0.938)**

## Iteration 22: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Adaptive group-testing (delta-debugging) acceptance with critical-set Pareto guard for post-recovery sensitivity batches
- **Score:** vs champion -0.00000; vs baseline +0.00311
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc
- **Patch scope:** 1 files, +100/-32 lines
- **Verdict reasons:** score -0.00000 below required gain +0.00030
- **nangate45/gcd: score +0.00000; WNS -0.0218->-0.0218 ns (d +0.0000); TNS -0.338->-0.338 ns (d +0.000)**
- **nangate45/aes: score -0.00001; WNS -0.0234->-0.0234 ns (d +0.0000); TNS -0.963->-0.976 ns (d -0.012)**
- **nangate45/ibex: score +0.00000; WNS -0.0649->-0.0649 ns (d +0.0000); TNS -28.942->-28.942 ns (d +0.000)**
- **nangate45/jpeg: score +0.00000; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -30.235->-30.235 ns (d +0.000)**

## Iteration 23: accepted · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Measured critical-sink load shielding (buffer the tolerant side sinks) for non-upsizable drivers as a third ILS move after champion recovery
- **Score:** vs champion +0.00088; vs baseline +0.00399
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/SplitLoadCandidate.cc, src/move/SplitLoadCandidate.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +337/-24 lines
- **nangate45/gcd: score +0.00000; WNS -0.0218->-0.0218 ns (d +0.0000); TNS -0.338->-0.338 ns (d +0.000)**
- **nangate45/aes: score +0.00088; WNS -0.0234->-0.0222 ns (d +0.0013); TNS -0.963->-0.942 ns (d +0.021)**
- **nangate45/ibex: score +0.00265; WNS -0.0649->-0.0552 ns (d +0.0097); TNS -28.942->-24.601 ns (d +4.342)**
- **nangate45/jpeg: score +0.00000; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -30.235->-30.156 ns (d +0.079)**
- **Dominant cause:** slow_slew
- **Lesson:** Centroid load shielding with real STA succeeds and commits on AES and Ibex, but ultra-high fanout nets with identical sink slacks require balanced tree decomposition, and unmonitored positive endpoints must be guarded against post-shield recovery regressions.
- **Dead end:** Single-buffer centroid insertion with a fixed relative-slack margin fails to activate on ultra-high fanout control nets whose sinks share identical arrival times.
- **Recommended next cluster:** buffering
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc::shieldTolerantLoads: Real STA checkpointing and best-of-3 buffer strength selection committed 9 buffers across AES, Ibex, and JPEG., src/rsz/src/policy/SetupLegacyPolicy.cc: Re-triggering greedy bottleneck recovery after successful shielding unlocked 79 additional sizing moves on Ibex.
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: Restricting the 64-endpoint guard set strictly to initial violating endpoints allowed positive-slack output instr_addr_o[24] to regress by 43.5 ps into negative slack., src/rsz/src/policy/SetupLegacyPolicy.cc: Skipping sequential drivers left the shared launch register ddin[8]/Q unbuffered across all 5 worst JPEG paths.
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/policy/SetupLegacyPolicy.hh
- **Files to avoid:** src/rsz/src/RepairHold.cc

=== Deterministic cluster-to-code map ===
## setup_strategy
Decision: which endpoints/paths to attack, in what order, how many moves per pass, acceptance criteria, TNS vs WNS budgeting, stopping rules, move-sequence policy
Editable implementation surface (59 files): MoveCommitter.cc, MoveCommitter.hh, MoveTracker.cc, MoveTracker.hh, OptimizationPolicyConfig.cc, OptimizationPolicyConfig.hh, Optimizer.cc, Optimizer.hh, OptimizerTypes.cc, OptimizerTypes.hh, PathGroupFilter.cc, PathGroupFilter.hh, RepairSetupAnalysisReport.cc, RepairSetupAnalysisReport.hh, RepairSetupAnalysisTarget.cc, RepairSetupAnalysisTarget.hh, RepairSetupContext.hh, RepairSetupMoveSampler.cc, RepairSetupMoveSampler.hh, RepairSetupMoveSnapshot.cc, RepairSetupMoveSnapshot.hh, RepairSetupProfiler.cc, RepairSetupProfiler.hh, RepairTargetCollector.cc, RepairTargetCollector.hh, move/MoveCandidate.cc, move/MoveCandidate.hh, move/MoveGenerator.cc, move/MoveGenerator.hh, policy/BatchSelector.cc, policy/BatchSelector.hh, policy/BottleneckAnalysis.cc, policy/BottleneckAnalysis.hh, policy/GlobalSizingPolicy.cc, policy/GlobalSizingPolicy.hh, policy/OptimizationPolicy.cc, policy/OptimizationPolicy.hh, policy/ParallelEvalState.cc, policy/ParallelEvalState.hh, policy/ProgressReporter.cc, policy/ProgressReporter.hh, policy/SetupCritVtSwapPolicy.cc, policy/SetupCritVtSwapPolicy.hh, policy/SetupDirectionalPolicy.cc, policy/SetupDirectionalPolicy.hh, policy/SetupLastGaspPolicy.cc, policy/SetupLastGaspPolicy.hh, policy/SetupLegacyBase.cc, policy/SetupLegacyBase.hh, policy/SetupLegacyPolicy.cc, policy/SetupLegacyPolicy.hh, policy/SetupParallelEvalPolicy.cc, policy/SetupParallelEvalPolicy.hh, policy/SetupReroutePolicy.cc, policy/SetupReroutePolicy.hh, policy/SetupTnsPolicy.cc, policy/SetupTnsPolicy.hh, policy/SetupWnsPolicy.cc, policy/SetupWnsPolicy.hh
Key read-only dependencies: BufferGenerator.cc, BufferToInvertersGenerator.cc, BufferedNet.cc, CloneGenerator.cc, Delay.cc, DelayEstimator.cc, EstimateParasitics.h, Graph.cc, GraphDelayCalc.cc, LRSubproblem.cc, MakeWireParasitics.h, Mode.cc, Opendp.h, Path.cc, PathEnd.cc, PathExpanded.cc, PathGroup.cc, Rebuffer.cc, RebufferMtCandidate.cc, RebufferMtGenerator.cc, RerouteGenerator.cc, Resizer.cc, Scene.cc, Search.cc, SizeDownFanoutGenerator.cc, SizeDownFanoutMtGenerator.cc, SizeUpMatchGenerator.cc, SizeUpMtCandidate.cc, SizeUpMtGenerator.cc, SplitLoadGenerator.cc
Mapped regression tests: 98
Graph (Graphify): 619 symbols in 48 graph communities (main: 16, 24, 21); leans on Pin, delayAsString, Scene, PinInfo, .repairPath, .add; shares communities with buffering

## sizing
Decision: how a cell size / VT / pin assignment is chosen for a driver (greedy slack-driven today) and how the resulting delay is estimated
Editable implementation surface (46 files): DelayEstimator.cc, DelayEstimator.hh, DelayEstimatorBufferTree.cc, DelayEstimatorInternal.hh, DelayEstimatorReporter.cc, DelayEstimatorReporter.hh, LRSubproblem.cc, LRSubproblem.hh, SwapPinsEquivalence.cc, SwapPinsEquivalence.hh, move/SizeDownFanoutCandidate.cc, move/SizeDownFanoutCandidate.hh, move/SizeDownFanoutGenerator.cc, move/SizeDownFanoutGenerator.hh, move/SizeDownFanoutMtCandidate.cc, move/SizeDownFanoutMtCandidate.hh, move/SizeDownFanoutMtGenerator.cc, move/SizeDownFanoutMtGenerator.hh, move/SizeUpCandidate.cc, move/SizeUpCandidate.hh, move/SizeUpGenerator.cc, move/SizeUpGenerator.hh, move/SizeUpMatchCandidate.cc, move/SizeUpMatchCandidate.hh, move/SizeUpMatchGenerator.cc, move/SizeUpMatchGenerator.hh, move/SizeUpMtCandidate.cc, move/SizeUpMtCandidate.hh, move/SizeUpMtGenerator.cc, move/SizeUpMtGenerator.hh, move/SwapPinsCandidate.cc, move/SwapPinsCandidate.hh, move/SwapPinsGenerator.cc, move/SwapPinsGenerator.hh, move/SwapPinsMtCandidate.cc, move/SwapPinsMtCandidate.hh, move/SwapPinsMtGenerator.cc, move/SwapPinsMtGenerator.hh, move/VtSwapCandidate.cc, move/VtSwapCandidate.hh, move/VtSwapGenerator.cc, move/VtSwapGenerator.hh, move/VtSwapMtCandidate.cc, move/VtSwapMtCandidate.hh, move/VtSwapMtGenerator.cc, move/VtSwapMtGenerator.hh
Key read-only dependencies: BufferedNet.cc, CloneGenerator.cc, Delay.cc, EstimateParasitics.h, Graph.cc, GraphDelayCalc.cc, MakeWireParasitics.h, MoveCandidate.cc, MoveCommitter.cc, MoveGenerator.cc, Opendp.h, OptimizationPolicyConfig.cc, OptimizerTypes.cc, Path.cc, PathEnd.cc, PathExpanded.cc, Rebuffer.cc, RebufferMtCandidate.cc, RebufferMtGenerator.cc, RepairSetupProfiler.cc, Resizer.cc, Scene.cc, Sta.cc
Mapped regression tests: 112
Graph (Graphify): 352 symbols in 35 graph communities (main: 23, 6, 45); leans on Pin, Scene, delayAsString, failReasonName, Logger, Parasitics; shares communities with buffering, setup_strategy, drv

## buffering
Decision: how buffer trees are built/selected for a net (van Ginneken style today), when to clone or split a load, where to insert, when to remove
Editable implementation surface (42 files): BufferedNet.cc, BufferedNet.hh, Rebuffer.cc, Rebuffer.hh, move/BufferCandidate.cc, move/BufferCandidate.hh, move/BufferGenerator.cc, move/BufferGenerator.hh, move/BufferToInvertersCandidate.cc, move/BufferToInvertersCandidate.hh, move/BufferToInvertersGenerator.cc, move/BufferToInvertersGenerator.hh, move/CloneCandidate.cc, move/CloneCandidate.hh, move/CloneGenerator.cc, move/CloneGenerator.hh, move/RebufferMtCandidate.cc, move/RebufferMtCandidate.hh, move/RebufferMtGenerator.cc, move/RebufferMtGenerator.hh, move/RebufferPlannerPool.cc, move/RebufferPlannerPool.hh, move/RerouteCandidate.cc, move/RerouteCandidate.hh, move/RerouteGenerator.cc, move/RerouteGenerator.hh, move/SplitLoadCandidate.cc, move/SplitLoadCandidate.hh, move/SplitLoadGenerator.cc, move/SplitLoadGenerator.hh, move/SplitLoadMtCandidate.cc, move/SplitLoadMtCandidate.hh, move/SplitLoadMtGenerator.cc, move/SplitLoadMtGenerator.hh, move/UnbufferCandidate.cc, move/UnbufferCandidate.hh, move/UnbufferGenerator.cc, move/UnbufferGenerator.hh, move/UnbufferMtCandidate.cc, move/UnbufferMtCandidate.hh, move/UnbufferMtGenerator.cc, move/UnbufferMtGenerator.hh
Key read-only dependencies: Delay.cc, DelayEstimator.cc, EstimateParasitics.h, Graph.cc, GraphDelayCalc.cc, MakeWireParasitics.h, Mode.cc, MoveCandidate.cc, MoveCommitter.cc, MoveGenerator.cc, OptimizerTypes.cc, Path.cc, PathExpanded.cc, RepairSetupProfiler.cc, Resizer.cc, Scene.cc, Search.cc, SizeDownFanoutMtGenerator.cc, Sta.cc, StaState.cc, SteinerTree.h
Mapped regression tests: 63
Graph (Graphify): 293 symbols in 27 graph communities (main: 12, 6, 81); leans on Scene, Logger, delayAsString, SteinerTree, Net, failReasonName; shares communities with sizing, setup_strategy, hold

## hold
Decision: how hold violations are fixed with minimal setup damage
Editable implementation surface (2 files): RepairHold.cc, RepairHold.hh
Key read-only dependencies: BufferedNet.cc, ClkNetwork.cc, Delay.cc, EstimateParasitics.h, Graph.cc, GraphDelayCalc.cc, MakeWireParasitics.h, Opendp.h, Path.cc, PathExpanded.cc, PathGroupFilter.cc, Search.cc, SearchPred.cc, TestRepairHold.cc
Mapped regression tests: 20
Graph (Graphify): 24 symbols in 4 graph communities (main: 127, 11, 13); leans on delayAsString, Pin, Edge, .repairHold; shares communities with setup_strategy, buffering, sizing

## drv
Decision: how slew / capacitance / fanout / long-wire violations are repaired before timing repair
Editable implementation surface (4 files): PreChecks.cc, PreChecks.hh, RepairDesign.cc, RepairDesign.hh
Key read-only dependencies: BufferedNet.cc, ClkNetwork.cc, Delay.cc, EstimateParasitics.h, Graph.cc, GraphDelayCalc.cc, MakeWireParasitics.h, Mode.cc, Path.cc, Search.cc, SearchPred.cc
Mapped regression tests: 58
Graph (Graphify): 47 symbols in 7 graph communities (main: 62, 184, 13); leans on Pin, Scene, Net, delayAsString; shares communities with buffering, setup_strategy, sizing

## timing_model
Decision: the estimates used to rank moves and budget skew/sequential timing
Editable implementation surface (6 files): DelayEstimatorBufferTree.cc, DelayEstimatorInternal.hh, SequentialTimingEstimator.cc, SequentialTimingEstimator.hh, SkewBudget.cc, SkewBudget.hh
Key read-only dependencies: ClkNetwork.cc, Delay.cc, DelayEstimator.cc, EstimateParasitics.h, Graph.cc, GraphDelayCalc.cc, MakeWireParasitics.h, Mode.cc, OptimizerTypes.cc, Path.cc, PathExpanded.cc, PocvMode.cc, Rebuffer.cc, RepairSetupProfiler.cc, Resizer.cc, Scene.cc
Mapped regression tests: 98
Graph (Graphify): 85 symbols in 5 graph communities (main: 26, 79, 172); leans on WireRC, lookupArcDelayAndSlew, makeEstimate, Scene, wireElmoreDelay, estimateReceiverInputSlew; shares communities with setup_strategy, buffering, hold

Write your plan as Markdown with sections: Observation, Cluster choice and why, Hypothesis (problem -> current
heuristic -> new approach -> why WNS/TNS improves -> risks), Implementation sketch (files/functions), Success
criteria (numbers to look for), Fallback if it fails. Then END with a JSON block:

```json
{"cluster": "<name>", "title": "<one line>", "hypothesis": "<3-6 sentences>", "files": ["src/...", ...],
 "evidence_iterations": [1, 2],
 "success_criteria": "<one line>", "risk": "<one line>", "rule_updates": "<optional: a rule to add/relax in rulebase.md or empty>"}
```
