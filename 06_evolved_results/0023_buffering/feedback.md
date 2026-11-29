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
