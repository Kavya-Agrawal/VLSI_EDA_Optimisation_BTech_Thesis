You are the **Planning Agent** of an evolution loop that improves OpenROAD's Resizer (`src/rsz`) so that
`repair_timing` leaves better WNS/TNS on placed designs. You do not write C++. You choose ONE algorithm
cluster and write a hypothesis that a coding sub-agent will implement in this iteration.

Iteration: 22. Champion so far: iteration 20 (score vs baseline +0.0031): Champion greedy TNS recovery stops at a local optimum because it only strengthens critical drivers and cannot speed up immovable FA_X1/HA_X1 chain stages whose delay is inflated by side loads, often c.
Benchmarks (tier A): nangate45/gcd, nangate45/aes, nangate45/ibex, nangate45/jpeg. Spend so far: spent $14.65 / 30.00, 11,625,713 tokens over 65 calls.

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
# Feedback for iteration 21 (0021_sizing, cluster sizing)

```
vs champion:
REJECT  score=+0.00037
  nangate45/gcd      WNS -0.0218 -> -0.0214 ns  TNS -0.338 -> -0.320 ns  score +0.00089
  nangate45/aes      WNS -0.0234 -> -0.0234 ns  TNS -0.963 -> -0.760 ns  score +0.00011
  nangate45/ibex     WNS -0.0649 -> -0.0594 ns  TNS -28.942 -> -17.514 ns  score +0.00190
  nangate45/jpeg     WNS -0.0853 -> -0.0882 ns  TNS -30.235 -> -29.297 ns  score -0.00142
  ! nangate45/jpeg: regresses -0.00142 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise

vs baseline:
ACCEPT  score=+0.00348
  nangate45/gcd      WNS -0.0234 -> -0.0214 ns  TNS -0.475 -> -0.320 ns  score +0.00547
  nangate45/aes      WNS -0.0258 -> -0.0234 ns  TNS -1.141 -> -0.760 ns  score +0.00184
  nangate45/ibex     WNS -0.0794 -> -0.0594 ns  TNS -65.665 -> -17.514 ns  score +0.00724
  nangate45/jpeg     WNS -0.0866 -> -0.0882 ns  TNS -32.403 -> -29.297 ns  score -0.00063
```

# Feedback (agent unavailable)

```
vs champion:
REJECT  score=+0.00037
  nangate45/gcd      WNS -0.0218 -> -0.0214 ns  TNS -0.338 -> -0.320 ns  score +0.00089
  nangate45/aes      WNS -0.0234 -> -0.0234 ns  TNS -0.963 -> -0.760 ns  score +0.00011
  nangate45/ibex     WNS -0.0649 -> -0.0594 ns  TNS -28.942 -> -17.514 ns  score +0.00190
  nangate45/jpeg     WNS -0.0853 -> -0.0882 ns  TNS -30.235 -> -29.297 ns  score -0.00142
  ! nangate45/jpeg: regresses -0.00142 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise

vs baseline:
ACCEPT  score=+0.00348
  nangate45/gcd      WNS -0.0234 -> -0.0214 ns  TNS -0.475 -> -0.320 ns  score +0.00547
  nangate45/aes      WNS -0.0258 -> -0.0234 ns  TNS -1.141 -> -0.760 ns  score +0.00184
  nangate45/ibex     WNS -0.0794 -> -0.0594 ns  TNS -65.665 -> -17.514 ns  score +0.00724
  nangate45/jpeg     WNS -0.0866 -> -0.0882 ns  TNS -32.403 -> -29.297 ns  score -0.00063
```

### nangate45/gcd

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `dpath.a_reg.out[4]$_DFFE_PP_/D` | -0.021415 | -0.024712 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 2 | `dpath.a_reg.out[5]$_DFFE_PP_/D` | -0.020867 | -0.023594 | 14 | 8 | 21662002.0 | high_fanout slow_slew | NAND4_X1@_688_/ZN (slew 21662002.0), DFF_X1@dpath.a_reg.out[6]$_DFFE_PP_/Q (slew 21637000.0) |
| 3 | `dpath.a_reg.out[14]$_DFFE_PP_/D` | -0.019315 | None | 14 | 4 | 29923000.0 | slow_slew | OAI21_X1@_759_/ZN (slew 29923000.0), DFF_X1@dpath.a_reg.out[8]$_DFFE_PP_/Q (slew 29259000.0) |
| 4 | `dpath.a_reg.out[9]$_DFFE_PP_/D` | -0.019235 | -0.022439 | 14 | 5 | 28771000.0 | slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 5 | `dpath.a_reg.out[1]$_DFFE_PP_/D` | -0.019119 | -0.021732 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 6 | `dpath.a_reg.out[3]$_DFFE_PP_/D` | -0.018924 | -0.022508 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 7 | `dpath.a_reg.out[6]$_DFFE_PP_/D` | -0.018524 | -0.023613 | 13 | 7 | 30000000.0 | slow_slew | NOR2_X2@_950_/ZN (slew 30000000.0), OAI21_X1@_976_/ZN (slew 26133002.0) |
| 8 | `dpath.a_reg.out[10]$_DFFE_PP_/D` | -0.018127 | None | 12 | 3 | 25047002.0 | slow_slew | NAND2_X1@_578_/ZN (slew 25047002.0), XNOR2_X2@_763_/ZN (slew 23333000.0) |
| 9 | `dpath.a_reg.out[2]$_DFFE_PP_/D` | -0.018076 | -0.021079 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 10 | `dpath.a_reg.out[0]$_DFFE_PP_/D` | -0.017565 | None | 14 | 5 | 28771000.0 | slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |

Tag histogram: slow_slew=38, io_constrained=18, high_fanout=11, near_zero=11

vs reference: improved 15, regressed 7, new in worst list 2, gone 2
- regressed `dpath.a_reg.out[14]$_DFFE_PP_/D`: -0.0165 -> -0.0193
- regressed `resp_msg[14]`: -0.0119 -> -0.0147
- regressed `resp_msg[12]`: -0.0019 -> -0.0020
- regressed `resp_msg[9]`: +0.0032 -> +0.0007
- regressed `resp_msg[8]`: +0.0212 -> +0.0040
- improved `dpath.a_reg.out[5]$_DFFE_PP_/D`: -0.0234 -> -0.0209
- improved `dpath.a_reg.out[4]$_DFFE_PP_/D`: -0.0226 -> -0.0214
- improved `dpath.a_reg.out[6]$_DFFE_PP_/D`: -0.0218 -> -0.0185
- improved `dpath.a_reg.out[12]$_DFFE_PP_/D`: -0.0213 -> -0.0174
- improved `dpath.a_reg.out[10]$_DFFE_PP_/D`: -0.0211 -> -0.0181

### nangate45/aes

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `sa23_sr[0]$_DFF_P_/D` | -0.023437 | -0.064183 | 15 | 7 | 63210004.0 | slow_slew | OAI33_X1@_15856_/ZN (slew 63210004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 2 | `sa23_sr[5]$_DFF_P_/D` | -0.022808 | -0.063612 | 16 | 7 | 61833004.0 | slow_slew | OAI33_X1@_16121_/ZN (slew 61833004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 3 | `sa23_sr[7]$_DFF_P_/D` | -0.022764 | None | 16 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X2@_13121_/ZN (slew 38074004.0) |
| 4 | `sa10_sr[3]$_DFF_P_/D` | -0.02193 | None | 15 | 7 | 75224000.0 | slow_slew | OAI33_X1@_19597_/ZN (slew 75224000.0), XNOR2_X2@_14882_/ZN (slew 62025000.0) |
| 5 | `sa23_sr[4]$_DFF_P_/D` | -0.021502 | -0.067301 | 14 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X1@_13133_/ZN (slew 46299000.0) |
| 6 | `sa11_sr[3]$_DFF_P_/D` | -0.020579 | None | 13 | 5 | 54910000.0 | slow_slew | XOR2_X2@_16092_/Z (slew 54909000.0), AOI222_X2@_16838_/ZN (slew 46332004.0) |
| 7 | `sa20_sr[7]$_DFF_P_/D` | -0.020467 | None | 13 | 7 | 57840004.0 | slow_slew | XOR2_X2@_14133_/Z (slew 57838000.0), AOI222_X2@_14250_/ZN (slew 42426004.0) |
| 8 | `sa01_sr[5]$_DFF_P_/D` | -0.019639 | None | 16 | 10 | 31823002.0 | high_fanout slow_slew | DFF_X1@sa31_sr[1]$_DFF_P_/Q (slew 31803002.0), XNOR2_X1@_12853_/ZN (slew 29612000.0) |
| 9 | `sa31_sr[3]$_DFF_P_/D` | -0.01875 | -0.076926 | 15 | 5 | 44625000.0 | slow_slew | XNOR2_X2@_11966_/ZN (slew 44583000.0), AOI221_X2@_15639_/ZN (slew 37495000.0) |
| 10 | `sa21_sr[1]$_DFF_P_/D` | -0.017765 | None | 14 | 5 | 43095000.0 | slow_slew | AOI222_X2@_20702_/ZN (slew 43095000.0), AOI221_X2@_20713_/ZN (slew 42378004.0) |

Tag histogram: slow_slew=40, io_constrained=20, high_fanout=8, near_zero=3

vs reference: improved 14, regressed 0, new in worst list 6, gone 6
- improved `sa33_sr[3]$_DFF_P_/D`: -0.0258 -> -0.0174
- improved `sa11_sr[3]$_DFF_P_/D`: -0.0247 -> -0.0206
- improved `sa23_sr[0]$_DFF_P_/D`: -0.0242 -> -0.0234
- improved `sa23_sr[5]$_DFF_P_/D`: -0.0234 -> -0.0228
- improved `sa23_sr[7]$_DFF_P_/D`: -0.0233 -> -0.0228

### nangate45/ibex

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D` | -0.059389 | -0.192484 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 2 | `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D` | -0.058836 | -0.191003 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 3 | `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D` | -0.058753 | -0.190917 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 4 | `gen_regfile_ff.register_file_i.rf_reg[566]$_DFFE_PN0P_/D` | -0.05875 | -0.191195 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 5 | `gen_regfile_ff.register_file_i.rf_reg[694]$_DFFE_PN0P_/D` | -0.058661 | -0.190967 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 6 | `gen_regfile_ff.register_file_i.rf_reg[790]$_DFFE_PN0P_/D` | -0.058396 | -0.190903 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 7 | `gen_regfile_ff.register_file_i.rf_reg[918]$_DFFE_PN0P_/D` | -0.058361 | -0.190553 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 8 | `gen_regfile_ff.register_file_i.rf_reg[758]$_DFFE_PN0P_/D` | -0.058293 | -0.190743 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 9 | `gen_regfile_ff.register_file_i.rf_reg[726]$_DFFE_PN0P_/D` | -0.058171 | -0.190621 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |
| 10 | `gen_regfile_ff.register_file_i.rf_reg[950]$_DFFE_PN0P_/D` | -0.058167 | -0.190384 | 37 | 943 | 2087709952.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087709952.0), AOI221_X2@_19754_/ZN (slew 65464000.0) |

Tag histogram: slow_slew=61, high_fanout=60, deep_logic=40, io_constrained=40, near_zero=10

vs reference: improved 15, regressed 6, new in worst list 15, gone 15
- regressed `instr_addr_o[24]`: +0.0305 -> -0.0104
- regressed `instr_addr_o[27]`: +0.0217 -> +0.0200
- regressed `instr_addr_o[20]`: +0.0709 -> +0.0533
- regressed `instr_addr_o[12]`: +0.1280 -> +0.1068
- regressed `data_addr_o[20]`: +0.1346 -> +0.1166
- improved `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D`: -0.0784 -> -0.0594
- improved `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D`: -0.0778 -> -0.0588
- improved `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D`: -0.0777 -> -0.0588
- improved `instr_addr_o[31]`: -0.0573 -> -0.0289
- improved `instr_addr_o[30]`: -0.0522 -> -0.0215

### nangate45/jpeg

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.088246 | None | 20 | 18 | 43147004.0 | deep_logic high_fanout slow_slew | NOR3_X1@_081688_/ZN (slew 43147004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 2 | `fdct_zigzag.dct_mod.dct_block_6.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.084287 | None | 20 | 12 | 29626002.0 | deep_logic high_fanout slow_slew | FA_X1@_108721_/S (slew 29625002.0), HA_X1@_115442_/S (slew 28111000.0) |
| 3 | `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.081866 | None | 22 | 9 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114253_/S (slew 34149000.0) |
| 4 | `fdct_zigzag.dct_mod.dct_block_2.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.081463 | None | 22 | 12 | 37803004.0 | deep_logic high_fanout slow_slew | HA_X1@_113899_/S (slew 37803004.0), AOI21_X1@_084848_/ZN (slew 29093000.0) |
| 5 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D` | -0.080741 | -0.111903 | 22 | 17 | 39042000.0 | deep_logic high_fanout slow_slew | FA_X1@_109354_/S (slew 39042000.0), HA_X1@_115805_/S (slew 37304000.0) |
| 6 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[16]$_DFFE_PP_/D` | -0.080432 | None | 20 | 15 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_115577_/S (slew 27498000.0) |
| 7 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.080039 | None | 22 | 11 | 36709000.0 | deep_logic high_fanout slow_slew | OAI221_X1@_102791_/ZN (slew 36709000.0), HA_X1@_114885_/S (slew 30005002.0) |
| 8 | `fdct_zigzag.dct_mod.dct_block_6.dct_unit_6.macu.mult_res[16]$_DFFE_PP_/D` | -0.079922 | None | 22 | 9 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114586_/S (slew 30332002.0) |
| 9 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.079787 | -0.116082 | 19 | 11 | 27432002.0 | deep_logic high_fanout slow_slew | HA_X1@_114583_/S (slew 27432002.0), FA_X1@_108402_/S (slew 23565000.0) |
| 10 | `fdct_zigzag.dct_mod.dct_block_4.dct_unit_4.macu.mult_res[16]$_DFFE_PP_/D` | -0.07932 | None | 21 | 34 | 46752000.0 | deep_logic high_fanout slow_slew | FA_X1@_112488_/S (slew 46750004.0), HA_X1@_114331_/S (slew 28207002.0) |

Tag histogram: slow_slew=60, high_fanout=40, io_constrained=40, deep_logic=20

vs reference: improved 8, regressed 1, new in worst list 11, gone 11
- regressed `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0831 -> -0.0882
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0866 -> -0.0843
- improved `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0853 -> -0.0789
- improved `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[15]$_DFFE_PP_/D`: -0.0847 -> -0.0776
- improved `fdct_zigzag.dct_mod.dct_block_2.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0843 -> -0.0815
- improved `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D`: -0.0829 -> -0.0770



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
# Rulebase (self-evolving)

The planner may add, relax or tighten rules here after each iteration. Keep rules short and testable.
Rules marked [fixed] are safety constraints and cannot be removed by agents.

## Safety [fixed]
- Only files under the candidate `rsz/` tree may be edited. Never touch OpenSTA, odb, dbSta or other modules.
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

=== Ledger (last entries) ===
# Hypotheses ledger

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
=== Durable cross-iteration experience ===
# Durable cross-iteration memory
All 21 records remain on disk. 19 are valid code experiments; 2 were accepted. Records marked infrastructure/no-code are not evidence about heuristic quality.

## Cluster portfolio
- buffering: 6 valid experiments, 0 accepted, best score +0.00000
- setup_strategy: 7 valid experiments, 2 accepted, best score +0.00206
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

## File outcome history
- HYPOTHESIS.md: 19 tries, 2 accepted, best +0.00206
- src/policy/SetupLegacyPolicy.cc: 8 tries, 2 accepted, best +0.00206
- src/policy/SetupLegacyPolicy.hh: 7 tries, 2 accepted, best +0.00206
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
## Iteration 14: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Joint path-window sizing by dynamic programming as a compound move inside the post-stock TNS-recovery phase
- **Score:** vs champion -0.00038; vs baseline +0.00168
- **Files planned:** src/move/PathWindowSizingGenerator.cc, src/move/PathWindowSizingGenerator.hh, src/LRSubproblem.cc, src/LRSubproblem.hh, src/policy/SetupLegacyPolicy.cc
- **Files changed:** src/policy/SetupLegacyPolicy.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +410/-17 lines
- **Verdict reasons:** score -0.00038 below required gain +0.00200
- **nangate45/gcd: score +0.00001; WNS -0.0222->-0.0222 ns (d -0.0000); TNS -0.342->-0.339 ns (d +0.003)**
- **nangate45/aes: score +0.00000; WNS -0.0241->-0.0241 ns (d +0.0000); TNS -0.999->-0.992 ns (d +0.007)**
- **nangate45/ibex: score -0.00089; WNS -0.0742->-0.0794 ns (d -0.0052); TNS -44.399->-34.985 ns (d +9.415)**
- **nangate45/jpeg: score -0.00064; WNS -0.0853->-0.0866 ns (d -0.0013); TNS -31.151->-31.095 ns (d +0.056)**
- **Dominant cause:** high_fanout
- **Lesson:** Joint sizing under a fixed stock-WNS floor displaced recovery moves and improved Ibex TNS by 21.20% versus champion while surrendering 5.205 ps of Ibex WNS and 1.289 ps of JPEG WNS.
- **Dead end:** Do not repeat default-slew four-stage master-only DP before fallback recovery under only a fixed stock-WNS floor; JPEG rejected 49 of 75 DP trials for WNS and retained the same 34 total recovery moves.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc compound journals and measured STA acceptance retained 15 Ibex and 14 JPEG DP trials, though their isolated TNS contribution is unmeasured, src/rsz/src/policy/SetupLegacyPolicy.cc window_dp counters expose predicted-gain failures and distinguish joint proposals from retained moves
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc::planWindow omits propagated input slew and explicit endpoint-violation weighting of side loads, src/rsz/src/policy/SetupLegacyPolicy.cc::runTnsRecovery tries DP first, skips fallback after acceptance and consumes the shared recovery budget, src/rsz/src/policy/SetupLegacyPolicy.cc fixed stock-WNS acceptance permits losing WNS gains already achieved during recovery
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/BufferGenerator.cc, src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/CloneGenerator.cc
- **Files to avoid:** src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/SkewBudget.cc

## Iteration 15: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** TNS-weighted critical-sink isolation with measured cut-point search on shared bottleneck nets, inside the post-stock recovery phase
- **Score:** vs champion -0.00064; vs baseline +0.00142
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/CloneGenerator.cc, src/move/CloneGenerator.hh
- **Files changed:** src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +186/-28 lines
- **Verdict reasons:** score -0.00064 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.0222->-0.0222 ns (d +0.0000); TNS -0.342->-0.342 ns (d +0.000)**
- **nangate45/aes: score -0.00128; WNS -0.0241->-0.0260 ns (d -0.0018); TNS -0.999->-1.057 ns (d -0.059)**
- **nangate45/ibex: score +0.00007; WNS -0.0742->-0.0740 ns (d +0.0002); TNS -44.399->-44.244 ns (d +0.155)**
- **nangate45/jpeg: score -0.00134; WNS -0.0853->-0.0880 ns (d -0.0027); TNS -31.151->-30.918 ns (d +0.233)**
- **Dominant cause:** deep_logic
- **Lesson:** Immediate-sink model-ranked SplitLoad cuts inside the stock loop regressed champion-relative score; test downstream-weighted cuts in an isolated measured phase with a monotonic WNS floor.
- **Dead end:** Do not repeat greedy-loop cut reranking with a first-order RC model and one lowest-drive buffer at the driver location.
- **Recommended next cluster:** buffering
- **Bad changes:** src/rsz/src/move/SplitLoadGenerator.cc: rankCutPoints changes stock-loop candidate ordering and yields score -0.00064 versus champion., src/rsz/src/move/SplitLoadGenerator.cc: immediate sink slack does not implement downstream violating-endpoint weighting., src/rsz/src/move/SplitLoadGenerator.cc: lowestDriveBufferCell and driver-location placement omit buffer-size and centroid searches.
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/SplitLoadCandidate.cc
- **Files to avoid:** src/rsz/src/policy/SetupParallelEvalPolicy.cc, src/rsz/src/SkewBudget.hh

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
