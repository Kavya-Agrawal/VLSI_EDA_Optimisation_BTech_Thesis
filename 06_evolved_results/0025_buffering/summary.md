# Candidate `0025_buffering`

tier A, variant `stressed`, replicates 1, evaluated 2026-12-01T14:05:16Z

## Verdict vs champion

```
REJECT  score=-0.00243
  nangate45/gcd      WNS -0.0218 -> -0.0218 ns  TNS -0.338 -> -0.338 ns  score +0.00000
  nangate45/aes      WNS -0.0222 -> -0.0311 ns  TNS -0.942 -> -1.401 ns  score -0.00862
  nangate45/ibex     WNS -0.0552 -> -0.0577 ns  TNS -24.601 -> -32.959 ns  score -0.00111
  nangate45/jpeg     WNS -0.0853 -> -0.0853 ns  TNS -30.156 -> -29.952 ns  score +0.00001
  ! nangate45/aes: WNS worse than reference by 1.21% of the period (limit 0.50%)
  ! nangate45/aes: regresses -0.00862 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
  ! score -0.00243 below required gain +0.00030
```

## Verdict vs baseline (stock OpenROAD)

```
ACCEPT  score=+0.00223
  nangate45/gcd      WNS -0.0234 -> -0.0218 ns  TNS -0.475 -> -0.338 ns  score +0.00438
  nangate45/aes      WNS -0.0258 -> -0.0311 ns  TNS -1.141 -> -1.401 ns  score -0.00505
  nangate45/ibex     WNS -0.0794 -> -0.0577 ns  TNS -65.665 -> -32.959 ns  score +0.00858
  nangate45/jpeg     WNS -0.0866 -> -0.0853 ns  TNS -32.403 -> -29.952 ns  score +0.00101
```

## Did the new logic run? (RSZ_EVOLVE counters per design)

- nangate45/gcd: {'kway_shield_targets_examined': 147, 'kway_shield_plans_feasible': 1, 'kway_shield_plans_k2plus': 0, 'kway_shield_plans_regq': 0, 'kway_shield_partition_differs_stock': 1, 'kway_shield_stock_fallback': 0, 'kway_shield_moves_committed': 1, 'kway_shield_buffers_inserted': 1, 'kway_shield_buffers_applied': 0, 'kway_shield_k2plus_applied': 0, 'kway_shield_regq_applied': 0, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 21, 'shield_rejected_wns': 21, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 0, 'shield_buffers_applied': 0, 'bottleneck_kept_first_pass': 17, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 10, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 10, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 1773, 'bottleneck_trials': 713, 'bottleneck_kept': 23, 'bottleneck_rejected_wns': 74, 'bottleneck_rejected_tns': 89}  | moves {'resized': 42, 'pins_swapped': 4} vs baseline {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: {'kway_shield_targets_examined': 666, 'kway_shield_plans_feasible': 128, 'kway_shield_plans_k2plus': 13, 'kway_shield_plans_regq': 0, 'kway_shield_partition_differs_stock': 128, 'kway_shield_stock_fallback': 2, 'kway_shield_moves_committed': 128, 'kway_shield_buffers_inserted': 143, 'kway_shield_buffers_applied': 54, 'kway_shield_k2plus_applied': 4, 'kway_shield_regq_applied': 0, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 45, 'shield_rejected_wns': 30, 'shield_rejected_endpoint': 13, 'shield_rejected_tns': 1, 'shield_buffers_applied': 1, 'bottleneck_kept_first_pass': 24, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 280, 'reclaim_batches_tried': 305, 'reclaim_batches_rejected': 278, 'reclaim_cells_committed_applied': 127, 'bottleneck_rounds': 9, 'bottleneck_drivers_ranked': 10828, 'bottleneck_trials': 535, 'bottleneck_kept': 25, 'bottleneck_rejected_wns': 40, 'bottleneck_rejected_tns': 45}  | moves {'buffers_removed': 13, 'buffers_inserted': 550, 'resized': 1388, 'pins_swapped': 166, 'cloned': 62} vs baseline {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}
- nangate45/ibex: {'kway_shield_targets_examined': 323, 'kway_shield_plans_feasible': 85, 'kway_shield_plans_k2plus': 15, 'kway_shield_plans_regq': 1, 'kway_shield_partition_differs_stock': 82, 'kway_shield_stock_fallback': 43, 'kway_shield_moves_committed': 85, 'kway_shield_buffers_inserted': 108, 'kway_shield_buffers_applied': 7, 'kway_shield_k2plus_applied': 3, 'kway_shield_regq_applied': 0, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 24, 'shield_rejected_wns': 21, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 2, 'shield_buffers_applied': 1, 'bottleneck_kept_first_pass': 30, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 26, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 26, 'bottleneck_rounds': 20, 'bottleneck_drivers_ranked': 14990, 'bottleneck_trials': 1400, 'bottleneck_kept': 95, 'bottleneck_rejected_wns': 97, 'bottleneck_rejected_tns': 373}  | moves {'buffers_inserted': 102, 'resized': 180, 'pins_swapped': 28, 'cloned': 10} vs baseline {'resized': 149, 'pins_swapped': 14, 'cloned': 9}
- nangate45/jpeg: {'kway_shield_targets_examined': 338, 'kway_shield_plans_feasible': 45, 'kway_shield_plans_k2plus': 3, 'kway_shield_plans_regq': 0, 'kway_shield_partition_differs_stock': 45, 'kway_shield_stock_fallback': 95, 'kway_shield_moves_committed': 45, 'kway_shield_buffers_inserted': 49, 'kway_shield_buffers_applied': 17, 'kway_shield_k2plus_applied': 7, 'kway_shield_regq_applied': 0, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 102, 'shield_rejected_wns': 83, 'shield_rejected_endpoint': 14, 'shield_rejected_tns': 5, 'shield_buffers_applied': 0, 'bottleneck_kept_first_pass': 34, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 233, 'reclaim_batches_tried': 15, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 233, 'bottleneck_rounds': 10, 'bottleneck_drivers_ranked': 42806, 'bottleneck_trials': 877, 'bottleneck_kept': 86, 'bottleneck_rejected_wns': 358, 'bottleneck_rejected_tns': 149}  | moves {'buffers_inserted': 94, 'resized': 340, 'pins_swapped': 125, 'cloned': 1} vs baseline {'resized': 282, 'pins_swapped': 117}

## Worst paths after repair (candidate)

### nangate45/gcd

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `dpath.a_reg.out[4]$_DFFE_PP_/D` | -0.021834 | -0.024712 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 2 | `dpath.a_reg.out[10]$_DFFE_PP_/D` | -0.0202 | None | 12 | 3 | 25412002.0 | slow_slew | NAND2_X1@_578_/ZN (slew 25412002.0), XNOR2_X2@_763_/ZN (slew 23333000.0) |
| 3 | `dpath.a_reg.out[5]$_DFFE_PP_/D` | -0.019986 | -0.023594 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 4 | `dpath.a_reg.out[9]$_DFFE_PP_/D` | -0.019654 | -0.022439 | 14 | 5 | 28771000.0 | slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 5 | `dpath.a_reg.out[1]$_DFFE_PP_/D` | -0.019538 | -0.021732 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 6 | `dpath.a_reg.out[3]$_DFFE_PP_/D` | -0.019343 | -0.022508 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 7 | `dpath.a_reg.out[6]$_DFFE_PP_/D` | -0.01926 | -0.023613 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 8 | `dpath.a_reg.out[2]$_DFFE_PP_/D` | -0.018495 | -0.021079 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 9 | `dpath.a_reg.out[0]$_DFFE_PP_/D` | -0.017984 | None | 14 | 5 | 28771000.0 | slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 10 | `dpath.a_reg.out[8]$_DFFE_PP_/D` | -0.017905 | -0.022223 | 14 | 8 | 28771000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[7]$_DFFE_PP_/Q (slew 28771000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |

Tag histogram: slow_slew=38, io_constrained=18, high_fanout=12, near_zero=11

vs reference: improved 15, regressed 7, new in worst list 2, gone 2
- regressed `resp_msg[7]`: -0.0038 -> -0.0045
- regressed `resp_msg[9]`: +0.0032 -> +0.0032
- regressed `resp_msg[8]`: +0.0212 -> +0.0045
- regressed `resp_msg[6]`: +0.0084 -> +0.0071
- regressed `resp_msg[5]`: +0.0160 -> +0.0157
- improved `dpath.a_reg.out[5]$_DFFE_PP_/D`: -0.0234 -> -0.0200
- improved `dpath.a_reg.out[4]$_DFFE_PP_/D`: -0.0226 -> -0.0218
- improved `dpath.a_reg.out[6]$_DFFE_PP_/D`: -0.0218 -> -0.0193
- improved `dpath.a_reg.out[12]$_DFFE_PP_/D`: -0.0213 -> -0.0176
- improved `dpath.a_reg.out[10]$_DFFE_PP_/D`: -0.0211 -> -0.0202

### nangate45/aes

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `sa33_sr[3]$_DFF_P_/D` | -0.03108 | None | 14 | 6 | 52278004.0 | slow_slew | XOR2_X2@_11703_/Z (slew 52275000.0), XNOR2_X2@_11700_/ZN (slew 37730000.0) |
| 2 | `sa32_sr[0]$_DFF_P_/D` | -0.027836 | None | 14 | 6 | 62609004.0 | slow_slew | OAI33_X1@_17439_/ZN (slew 62609004.0), XOR2_X2@_13926_/Z (slew 46414000.0) |
| 3 | `sa23_sr[4]$_DFF_P_/D` | -0.027593 | -0.067301 | 15 | 8 | 58396004.0 | high_fanout slow_slew | XOR2_X2@_13050_/Z (slew 58396004.0), DFF_X1@sa31_sr[7]$_DFF_P_/Q (slew 36154000.0) |
| 4 | `sa11_sr[4]$_DFF_P_/D` | -0.027382 | None | 14 | 5 | 85052000.0 | slow_slew | XNOR2_X1@clone8431/ZN (slew 85052000.0), AOI221_X1@_16860_/ZN (slew 56539000.0) |
| 5 | `sa11_sr[3]$_DFF_P_/D` | -0.0271 | None | 14 | 7 | 65807000.0 | slow_slew | XOR2_X2@_16432_/Z (slew 65806004.0), AOI222_X2@_16838_/ZN (slew 46330004.0) |
| 6 | `sa02_sr[2]$_DFF_P_/D` | -0.026586 | None | 15 | 14 | 55460000.0 | high_fanout slow_slew | XOR2_X2@_13240_/Z (slew 55458004.0), AOI221_X2@_20083_/ZN (slew 34274000.0) |
| 7 | `sa31_sr[3]$_DFF_P_/D` | -0.025446 | -0.076926 | 16 | 9 | 42782004.0 | high_fanout slow_slew | AOI222_X2@_15631_/ZN (slew 42782004.0), OAI22_X1@_15629_/ZN (slew 38134004.0) |
| 8 | `sa23_sr[5]$_DFF_P_/D` | -0.024365 | -0.063612 | 15 | 13 | 61830000.0 | high_fanout slow_slew | OAI33_X1@_16121_/ZN (slew 61830000.0), XOR2_X2@_13081_/Z (slew 54431000.0) |
| 9 | `sa33_sr[7]$_DFF_P_/D` | -0.023806 | None | 15 | 9 | 52276000.0 | high_fanout slow_slew | XOR2_X2@_11703_/Z (slew 52275000.0), OAI221_X1@_11846_/ZN (slew 43415000.0) |
| 10 | `sa02_sr[7]$_DFF_P_/D` | -0.023644 | None | 15 | 13 | 45017000.0 | high_fanout slow_slew | OAI221_X1@_13307_/ZN (slew 45017000.0), AOI221_X2@_13319_/ZN (slew 44031004.0) |

Tag histogram: slow_slew=40, io_constrained=20, high_fanout=10

vs reference: improved 3, regressed 8, new in worst list 9, gone 9
- regressed `sa33_sr[3]$_DFF_P_/D`: -0.0258 -> -0.0311
- regressed `sa23_sr[4]$_DFF_P_/D`: -0.0219 -> -0.0276
- regressed `sa11_sr[3]$_DFF_P_/D`: -0.0247 -> -0.0271
- regressed `sa31_sr[3]$_DFF_P_/D`: -0.0190 -> -0.0254
- regressed `sa23_sr[5]$_DFF_P_/D`: -0.0234 -> -0.0244
- improved `sa23_sr[0]$_DFF_P_/D`: -0.0242 -> -0.0226
- improved `sa23_sr[7]$_DFF_P_/D`: -0.0233 -> -0.0224
- improved `sa23_sr[6]$_DFF_P_/D`: -0.0218 -> -0.0218

### nangate45/ibex

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D` | -0.057673 | -0.192484 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 2 | `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D` | -0.05712 | -0.191003 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 3 | `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D` | -0.057037 | -0.190917 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 4 | `gen_regfile_ff.register_file_i.rf_reg[566]$_DFFE_PN0P_/D` | -0.057035 | -0.191195 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 5 | `gen_regfile_ff.register_file_i.rf_reg[694]$_DFFE_PN0P_/D` | -0.056945 | -0.190967 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 6 | `gen_regfile_ff.register_file_i.rf_reg[790]$_DFFE_PN0P_/D` | -0.05668 | -0.190903 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 7 | `gen_regfile_ff.register_file_i.rf_reg[918]$_DFFE_PN0P_/D` | -0.056645 | -0.190553 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 8 | `gen_regfile_ff.register_file_i.rf_reg[758]$_DFFE_PN0P_/D` | -0.056578 | -0.190743 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 9 | `gen_regfile_ff.register_file_i.rf_reg[726]$_DFFE_PN0P_/D` | -0.056455 | -0.190621 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 10 | `gen_regfile_ff.register_file_i.rf_reg[950]$_DFFE_PN0P_/D` | -0.056452 | -0.190384 | 40 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |

Tag histogram: slow_slew=61, high_fanout=60, deep_logic=40, io_constrained=40, near_zero=9

vs reference: improved 15, regressed 10, new in worst list 15, gone 15
- regressed `instr_addr_o[22]`: +0.0001 -> -0.0120
- regressed `instr_addr_o[27]`: +0.0217 -> -0.0025
- regressed `instr_addr_o[24]`: +0.0305 -> +0.0054
- regressed `instr_addr_o[23]`: +0.0106 -> +0.0070
- regressed `instr_addr_o[26]`: +0.0267 -> +0.0138
- improved `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D`: -0.0784 -> -0.0577
- improved `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D`: -0.0778 -> -0.0571
- improved `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D`: -0.0777 -> -0.0570
- improved `instr_addr_o[31]`: -0.0573 -> -0.0520
- improved `instr_addr_o[30]`: -0.0522 -> -0.0364

### nangate45/jpeg

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.085302 | None | 22 | 15 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114238_/S (slew 27197000.0) |
| 2 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[15]$_DFFE_PP_/D` | -0.084674 | None | 20 | 15 | 40669004.0 | deep_logic high_fanout slow_slew | HA_X1@_115122_/S (slew 40669004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 3 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D` | -0.083636 | -0.111903 | 22 | 17 | 39042000.0 | deep_logic high_fanout slow_slew | FA_X1@_109354_/S (slew 39042000.0), HA_X1@_115805_/S (slew 37304000.0) |
| 4 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.08352 | None | 21 | 15 | 39442000.0 | deep_logic high_fanout slow_slew | OAI221_X1@_095447_/ZN (slew 39442000.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 5 | `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.08171 | None | 22 | 9 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114253_/S (slew 34149000.0) |
| 6 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.0816 | None | 23 | 17 | 38575004.0 | deep_logic high_fanout slow_slew | HA_X1@_115070_/S (slew 38575004.0), AOI21_X1@_081689_/ZN (slew 34703004.0) |
| 7 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D` | -0.081423 | None | 23 | 17 | 38575004.0 | deep_logic high_fanout slow_slew | HA_X1@_115070_/S (slew 38575004.0), AOI21_X1@_081689_/ZN (slew 34703004.0) |
| 8 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.081301 | None | 21 | 15 | 40669004.0 | deep_logic high_fanout slow_slew | HA_X1@_115122_/S (slew 40669004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 9 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.081141 | None | 21 | 15 | 39746004.0 | deep_logic high_fanout slow_slew | HA_X1@_113788_/S (slew 39746004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 10 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_4.macu.mult_res[16]$_DFFE_PP_/D` | -0.080806 | None | 22 | 34 | 35675000.0 | deep_logic high_fanout slow_slew | HA_X1@_113634_/S (slew 35675000.0), AOI21_X1@_080795_/ZN (slew 30058002.0) |

Tag histogram: slow_slew=60, high_fanout=40, io_constrained=40, deep_logic=20

vs reference: improved 15, regressed 0, new in worst list 9, gone 9
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0866 -> -0.0778
- improved `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0831 -> -0.0816
- improved `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D`: -0.0829 -> -0.0814
- improved `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0825 -> -0.0817
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_6.macu.mult_res[16]$_DFFE_PP_/D`: -0.0823 -> -0.0790

## Gates

```
gates: PASS
  unit  PASSED   //src/rsz/test:TestInsertBuffer
  unit  PASSED   //src/rsz/test:TestNestedJournal
  unit  PASSED   //src/rsz/test:TestPreChecks
  unit  PASSED   //src/rsz/test:TestSkewBudget
  unit  PASSED   //src/rsz/test:TestResizer
  unit  PASSED   //src/rsz/test:cpp_tests
  smoke ok       repair_setup1
  smoke ok       repair_setup2
  smoke ok       repair_setup3
  smoke ok       repair_setup4
  smoke ok       repair_setup5
  smoke ok       repair_hold1
  smoke ok       repair_hold2
  smoke ok       repair_hold3
  smoke ok       repair_design1
  smoke ok       repair_design2
  smoke ok       repair_setup4_hier
  smoke ok       repair_setup9_hier
  smoke ok       split_load_hier
  smoke ok       repair_setup_split_load_hier_only
```
