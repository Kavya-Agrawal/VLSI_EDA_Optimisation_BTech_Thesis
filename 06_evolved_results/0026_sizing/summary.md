# Candidate `0026_sizing`

tier A, variant `stressed`, replicates 1, evaluated 2026-12-01T14:20:43Z

## Verdict vs champion

```
REJECT  score=-0.00219
  nangate45/gcd      WNS -0.0218 -> -0.0219 ns  TNS -0.338 -> -0.368 ns  score -0.00037
  nangate45/aes      WNS -0.0222 -> -0.0265 ns  TNS -0.942 -> -0.919 ns  score -0.00415
  nangate45/ibex     WNS -0.0552 -> -0.0660 ns  TNS -24.601 -> -21.946 ns  score -0.00377
  nangate45/jpeg     WNS -0.0853 -> -0.0860 ns  TNS -30.156 -> -30.419 ns  score -0.00048
  ! nangate45/aes: WNS worse than reference by 0.59% of the period (limit 0.50%)
  ! nangate45/ibex: WNS worse than reference by 0.55% of the period (limit 0.50%)
  ! nangate45/aes: regresses -0.00415 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
  ! score -0.00219 below required gain +0.00030
```

## Verdict vs baseline (stock OpenROAD)

```
ACCEPT  score=+0.00247
  nangate45/gcd      WNS -0.0234 -> -0.0219 ns  TNS -0.475 -> -0.368 ns  score +0.00401
  nangate45/aes      WNS -0.0258 -> -0.0265 ns  TNS -1.141 -> -0.919 ns  score -0.00058
  nangate45/ibex     WNS -0.0794 -> -0.0660 ns  TNS -65.665 -> -21.946 ns  score +0.00592
  nangate45/jpeg     WNS -0.0866 -> -0.0860 ns  TNS -32.403 -> -30.419 ns  score +0.00052
```

## Did the new logic run? (RSZ_EVOLVE counters per design)

- nangate45/gcd: {'pin_perm_cells_evaluated': 1311, 'pin_perm_assignments_scored': 1535, 'pin_perm_candidates': 29, 'pin_perm_multi_swap_candidates': 0, 'cells_changed_vs_stock_choice': 13, 'pin_perm_vetoed_stock_swap': 372, 'pin_perm_moves_committed': 29, 'pin_perm_applied': 4, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 27, 'shield_rejected_wns': 27, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 0, 'shield_buffers_applied': 0, 'bottleneck_kept_first_pass': 2, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 15, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 15, 'bottleneck_rounds': 6, 'bottleneck_drivers_ranked': 935, 'bottleneck_trials': 385, 'bottleneck_kept': 4, 'bottleneck_rejected_wns': 63, 'bottleneck_rejected_tns': 22}  | moves {'resized': 60, 'pins_swapped': 4} vs baseline {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: {'pin_perm_cells_evaluated': 2014, 'pin_perm_assignments_scored': 2276, 'pin_perm_candidates': 337, 'pin_perm_multi_swap_candidates': 17, 'cells_changed_vs_stock_choice': 151, 'pin_perm_vetoed_stock_swap': 398, 'pin_perm_moves_committed': 337, 'pin_perm_applied': 224, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 51, 'shield_rejected_wns': 32, 'shield_rejected_endpoint': 16, 'shield_rejected_tns': 1, 'shield_buffers_applied': 2, 'bottleneck_kept_first_pass': 29, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 281, 'reclaim_batches_tried': 300, 'reclaim_batches_rejected': 265, 'reclaim_cells_committed_applied': 142, 'bottleneck_rounds': 14, 'bottleneck_drivers_ranked': 16160, 'bottleneck_trials': 780, 'bottleneck_kept': 38, 'bottleneck_rejected_wns': 7, 'bottleneck_rejected_tns': 74}  | moves {'buffers_removed': 8, 'buffers_inserted': 557, 'resized': 1584, 'pins_swapped': 238, 'cloned': 70} vs baseline {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}
- nangate45/ibex: {'pin_perm_cells_evaluated': 6775, 'pin_perm_assignments_scored': 27829, 'pin_perm_candidates': 127, 'pin_perm_multi_swap_candidates': 26, 'cells_changed_vs_stock_choice': 75, 'pin_perm_vetoed_stock_swap': 835, 'pin_perm_moves_committed': 127, 'pin_perm_applied': 63, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 21, 'shield_rejected_wns': 21, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 0, 'shield_buffers_applied': 0, 'bottleneck_kept_first_pass': 35, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 27, 'reclaim_batches_tried': 7, 'reclaim_batches_rejected': 3, 'reclaim_cells_committed_applied': 26, 'bottleneck_rounds': 15, 'bottleneck_drivers_ranked': 10250, 'bottleneck_trials': 949, 'bottleneck_kept': 52, 'bottleneck_rejected_wns': 91, 'bottleneck_rejected_tns': 116}  | moves {'buffers_inserted': 110, 'resized': 268, 'pins_swapped': 63, 'cloned': 20} vs baseline {'resized': 149, 'pins_swapped': 14, 'cloned': 9}
- nangate45/jpeg: {'pin_perm_cells_evaluated': 1493, 'pin_perm_assignments_scored': 3569, 'pin_perm_candidates': 314, 'pin_perm_multi_swap_candidates': 35, 'cells_changed_vs_stock_choice': 184, 'pin_perm_vetoed_stock_swap': 420, 'pin_perm_moves_committed': 314, 'pin_perm_applied': 72, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 102, 'shield_rejected_wns': 69, 'shield_rejected_endpoint': 18, 'shield_rejected_tns': 10, 'shield_buffers_applied': 5, 'bottleneck_kept_first_pass': 30, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 233, 'reclaim_batches_tried': 38, 'reclaim_batches_rejected': 20, 'reclaim_cells_committed_applied': 224, 'bottleneck_rounds': 12, 'bottleneck_drivers_ranked': 50771, 'bottleneck_trials': 1196, 'bottleneck_kept': 75, 'bottleneck_rejected_wns': 601, 'bottleneck_rejected_tns': 154}  | moves {'resized': 308, 'pins_swapped': 72, 'cloned': 1} vs baseline {'resized': 282, 'pins_swapped': 117}

## Worst paths after repair (candidate)

### nangate45/gcd

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `dpath.a_reg.out[5]$_DFFE_PP_/D` | -0.021854 | -0.023594 | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 2 | `dpath.a_reg.out[1]$_DFFE_PP_/D` | -0.021628 | -0.021732 | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 3 | `dpath.a_reg.out[6]$_DFFE_PP_/D` | -0.021296 | -0.023613 | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 4 | `dpath.a_reg.out[4]$_DFFE_PP_/D` | -0.021138 | -0.024712 | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 5 | `dpath.a_reg.out[0]$_DFFE_PP_/D` | -0.020896 | None | 14 | 5 | 28140000.0 | slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 6 | `dpath.a_reg.out[2]$_DFFE_PP_/D` | -0.020615 | -0.021079 | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 7 | `dpath.a_reg.out[8]$_DFFE_PP_/D` | -0.020212 | -0.022223 | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 8 | `dpath.a_reg.out[12]$_DFFE_PP_/D` | -0.019396 | -0.022143 | 15 | 3 | 28140000.0 | slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), OAI21_X1@_796_/ZN (slew 26068000.0) |
| 9 | `dpath.a_reg.out[3]$_DFFE_PP_/D` | -0.01935 | -0.022508 | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |
| 10 | `dpath.a_reg.out[7]$_DFFE_PP_/D` | -0.019342 | None | 14 | 8 | 28140000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[11]$_DFFE_PP_/Q (slew 28140000.0), AOI21_X4@_604_/ZN (slew 27907002.0) |

Tag histogram: slow_slew=38, io_constrained=18, high_fanout=13, near_zero=11

vs reference: improved 15, regressed 15, new in worst list 2, gone 2
- regressed `dpath.a_reg.out[1]$_DFFE_PP_/D`: -0.0209 -> -0.0216
- regressed `dpath.a_reg.out[0]$_DFFE_PP_/D`: -0.0188 -> -0.0209
- regressed `dpath.a_reg.out[2]$_DFFE_PP_/D`: -0.0199 -> -0.0206
- regressed `dpath.a_reg.out[8]$_DFFE_PP_/D`: -0.0197 -> -0.0202
- regressed `dpath.a_reg.out[14]$_DFFE_PP_/D`: -0.0165 -> -0.0184
- improved `dpath.a_reg.out[5]$_DFFE_PP_/D`: -0.0234 -> -0.0219
- improved `dpath.a_reg.out[4]$_DFFE_PP_/D`: -0.0226 -> -0.0211
- improved `dpath.a_reg.out[6]$_DFFE_PP_/D`: -0.0218 -> -0.0213
- improved `dpath.a_reg.out[12]$_DFFE_PP_/D`: -0.0213 -> -0.0194
- improved `dpath.a_reg.out[10]$_DFFE_PP_/D`: -0.0211 -> -0.0193

### nangate45/aes

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `sa11_sr[3]$_DFF_P_/D` | -0.026532 | None | 16 | 10 | 48071004.0 | high_fanout slow_slew | XNOR2_X2@_16091_/ZN (slew 48069000.0), AOI222_X2@_16838_/ZN (slew 46331000.0) |
| 2 | `sa23_sr[4]$_DFF_P_/D` | -0.025101 | -0.067301 | 14 | 5 | 43174000.0 | slow_slew | OAI222_X1@_16077_/ZN (slew 43174000.0), XNOR2_X2@_13044_/ZN (slew 39691004.0) |
| 3 | `sa10_sr[3]$_DFF_P_/D` | -0.023573 | None | 14 | 4 | 58183000.0 | slow_slew | OAI33_X1@_19597_/ZN (slew 58183000.0), XNOR2_X2@_14869_/ZN (slew 45557000.0) |
| 4 | `sa20_sr[4]$_DFF_P_/D` | -0.023025 | None | 17 | 6 | 35833004.0 | slow_slew | OAI221_X1@_18460_/ZN (slew 35833004.0), BUF_X1@place7321/Z (slew 33342002.0) |
| 5 | `sa33_sr[3]$_DFF_P_/D` | -0.021425 | None | 16 | 11 | 51044000.0 | high_fanout slow_slew | XNOR2_X2@_11702_/ZN (slew 51042004.0), AOI221_X2@_14665_/ZN (slew 47715004.0) |
| 6 | `sa23_sr[5]$_DFF_P_/D` | -0.020779 | -0.063612 | 16 | 5 | 39691004.0 | slow_slew | XNOR2_X2@_13044_/ZN (slew 39691004.0), XOR2_X2@_13069_/Z (slew 36853000.0) |
| 7 | `sa23_sr[0]$_DFF_P_/D` | -0.020742 | -0.064183 | 15 | 5 | 63058000.0 | slow_slew | OAI33_X1@_15856_/ZN (slew 63058000.0), NOR2_X1@_15835_/ZN (slew 46586000.0) |
| 8 | `sa02_sr[3]$_DFF_P_/D` | -0.018992 | None | 16 | 8 | 47014004.0 | high_fanout slow_slew | AOI222_X1@_20110_/ZN (slew 47014004.0), DFF_X1@sa12_sr[0]$_DFF_P_/Q (slew 38824000.0) |
| 9 | `sa31_sr[3]$_DFF_P_/D` | -0.018914 | -0.076926 | 17 | 42 | 43597004.0 | high_fanout slow_slew | XNOR2_X2@_11983_/ZN (slew 43559000.0), AOI21_X1@_15636_/ZN (slew 38139000.0) |
| 10 | `sa11_sr[4]$_DFF_P_/D` | -0.01869 | None | 16 | 5 | 41849000.0 | slow_slew | AOI221_X1@_16856_/ZN (slew 41849000.0), DFF_X1@sa12_sr[0]$_DFF_P_/Q (slew 38824000.0) |

Tag histogram: slow_slew=40, io_constrained=20, high_fanout=8

vs reference: improved 8, regressed 3, new in worst list 9, gone 9
- regressed `sa11_sr[3]$_DFF_P_/D`: -0.0247 -> -0.0265
- regressed `sa23_sr[4]$_DFF_P_/D`: -0.0219 -> -0.0251
- regressed `sa10_sr[3]$_DFF_P_/D`: -0.0227 -> -0.0236
- improved `sa33_sr[3]$_DFF_P_/D`: -0.0258 -> -0.0214
- improved `sa23_sr[0]$_DFF_P_/D`: -0.0242 -> -0.0207
- improved `sa23_sr[5]$_DFF_P_/D`: -0.0234 -> -0.0208
- improved `sa23_sr[7]$_DFF_P_/D`: -0.0233 -> -0.0168
- improved `sa20_sr[7]$_DFF_P_/D`: -0.0227 -> -0.0169

### nangate45/ibex

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D` | -0.066045 | -0.192484 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 2 | `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D` | -0.065733 | -0.190917 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 3 | `gen_regfile_ff.register_file_i.rf_reg[694]$_DFFE_PN0P_/D` | -0.06564 | -0.190967 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 4 | `gen_regfile_ff.register_file_i.rf_reg[790]$_DFFE_PN0P_/D` | -0.065535 | -0.190903 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 5 | `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D` | -0.06551 | -0.191003 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 6 | `gen_regfile_ff.register_file_i.rf_reg[566]$_DFFE_PN0P_/D` | -0.065335 | -0.191195 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 7 | `gen_regfile_ff.register_file_i.rf_reg[758]$_DFFE_PN0P_/D` | -0.065277 | -0.190743 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 8 | `gen_regfile_ff.register_file_i.rf_reg[534]$_DFFE_PN0P_/D` | -0.065201 | -0.190521 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 9 | `gen_regfile_ff.register_file_i.rf_reg[246]$_DFFE_PN0P_/D` | -0.065128 | None | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 10 | `gen_regfile_ff.register_file_i.rf_reg[726]$_DFFE_PN0P_/D` | -0.065072 | -0.190621 | 36 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |

Tag histogram: slow_slew=61, high_fanout=60, deep_logic=40, io_constrained=40, near_zero=9

vs reference: improved 15, regressed 9, new in worst list 15, gone 15
- regressed `instr_addr_o[22]`: +0.0001 -> -0.0032
- regressed `instr_addr_o[24]`: +0.0305 -> +0.0122
- regressed `data_addr_o[31]`: +0.0321 -> +0.0211
- regressed `instr_addr_o[12]`: +0.1280 -> +0.1186
- regressed `instr_addr_o[18]`: +0.1359 -> +0.1317
- improved `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D`: -0.0784 -> -0.0660
- improved `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D`: -0.0778 -> -0.0655
- improved `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D`: -0.0777 -> -0.0657
- improved `instr_addr_o[31]`: -0.0573 -> -0.0477
- improved `instr_addr_o[30]`: -0.0522 -> -0.0029

### nangate45/jpeg

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.085978 | None | 23 | 50 | 28272000.0 | deep_logic high_fanout slow_slew | HA_X1@_114387_/S (slew 28272000.0), OAI21_X1@_096477_/ZN (slew 26009002.0) |
| 2 | `fdct_zigzag.dct_mod.dct_block_2.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.085289 | None | 20 | 12 | 33743004.0 | deep_logic high_fanout slow_slew | HA_X1@_115396_/S (slew 33743004.0), AOI21_X1@_106308_/ZN (slew 26568000.0) |
| 3 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[15]$_DFFE_PP_/D` | -0.084674 | None | 20 | 15 | 40669004.0 | deep_logic high_fanout slow_slew | HA_X1@_115122_/S (slew 40669004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 4 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.08448 | None | 22 | 15 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114238_/S (slew 27197000.0) |
| 5 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[16]$_DFFE_PP_/D` | -0.084338 | None | 23 | 11 | 27436000.0 | deep_logic high_fanout slow_slew | HA_X1@_115119_/S (slew 27436000.0), OAI21_X1@_102844_/ZN (slew 25339000.0) |
| 6 | `fdct_zigzag.dct_mod.dct_block_2.dct_unit_4.macu.mult_res[16]$_DFFE_PP_/D` | -0.083953 | None | 24 | 12 | 37803004.0 | deep_logic high_fanout slow_slew | HA_X1@_113899_/S (slew 37803004.0), OAI21_X1@_084819_/ZN (slew 27558002.0) |
| 7 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.08352 | None | 21 | 15 | 39442000.0 | deep_logic high_fanout slow_slew | OAI221_X1@_095447_/ZN (slew 39442000.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 8 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.081539 | None | 23 | 17 | 38575004.0 | deep_logic high_fanout slow_slew | HA_X1@_115070_/S (slew 38575004.0), AOI21_X1@_081689_/ZN (slew 34703004.0) |
| 9 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D` | -0.081362 | None | 23 | 17 | 38575004.0 | deep_logic high_fanout slow_slew | HA_X1@_115070_/S (slew 38575004.0), AOI21_X1@_081689_/ZN (slew 34703004.0) |
| 10 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.081301 | None | 21 | 15 | 40669004.0 | deep_logic high_fanout slow_slew | HA_X1@_115122_/S (slew 40669004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |

Tag histogram: slow_slew=60, high_fanout=40, io_constrained=40, deep_logic=20

vs reference: improved 15, regressed 2, new in worst list 8, gone 8
- regressed `fdct_zigzag.dct_mod.dct_block_5.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0857 -> -0.0860
- regressed `fdct_zigzag.dct_mod.dct_block_2.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0843 -> -0.0853
- improved `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0853 -> -0.0845
- improved `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0831 -> -0.0815
- improved `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D`: -0.0829 -> -0.0814
- improved `fdct_zigzag.dct_mod.dct_block_3.dct_unit_3.macu.mult_res[16]$_DFFE_PP_/D`: -0.0827 -> -0.0809
- improved `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0825 -> -0.0807

## Gates

```
gates: PASS
  unit  PASSED   //src/rsz/test:TestInsertBuffer
  unit  PASSED   //src/rsz/test:TestNestedJournal
  unit  PASSED   //src/rsz/test:TestPreChecks
  unit  PASSED   //src/rsz/test:TestResizer
  unit  PASSED   //src/rsz/test:TestSkewBudget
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
