# Candidate `0022_setup_strategy`

tier A, variant `stressed`, replicates 1, evaluated 2026-11-29T22:13:45Z

## Verdict vs champion

```
REJECT  score=-0.00000
  nangate45/gcd      WNS -0.0218 -> -0.0218 ns  TNS -0.338 -> -0.338 ns  score +0.00000
  nangate45/aes      WNS -0.0234 -> -0.0234 ns  TNS -0.963 -> -0.976 ns  score -0.00001
  nangate45/ibex     WNS -0.0649 -> -0.0649 ns  TNS -28.942 -> -28.942 ns  score +0.00000
  nangate45/jpeg     WNS -0.0853 -> -0.0853 ns  TNS -30.235 -> -30.235 ns  score +0.00000
  ! score -0.00000 below required gain +0.00030
```

## Verdict vs baseline (stock OpenROAD)

```
ACCEPT  score=+0.00311
  nangate45/gcd      WNS -0.0234 -> -0.0218 ns  TNS -0.475 -> -0.338 ns  score +0.00458
  nangate45/aes      WNS -0.0258 -> -0.0234 ns  TNS -1.141 -> -0.976 ns  score +0.00172
  nangate45/ibex     WNS -0.0794 -> -0.0649 ns  TNS -65.665 -> -28.942 ns  score +0.00534
  nangate45/jpeg     WNS -0.0866 -> -0.0853 ns  TNS -32.403 -> -30.235 ns  score +0.00079
```

## Did the new logic run? (RSZ_EVOLVE counters per design)

- nangate45/gcd: {'bottleneck_kept_first_pass': 17, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 10, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 10, 'gt_moves_recovered_from_rejected_applied': 0, 'gt_moves_dropped_from_accepted': 0, 'gt_bisect_splits': 0, 'gt_culprits_tabu': 0, 'gt_tabu_skipped': 0, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 1773, 'bottleneck_trials': 713, 'bottleneck_kept': 23, 'bottleneck_rejected_wns': 74, 'bottleneck_rejected_tns': 89}  | moves {'resized': 42, 'pins_swapped': 4} vs baseline {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: {'bottleneck_kept_first_pass': 22, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 250, 'reclaim_batches_tried': 201, 'reclaim_batches_rejected': 176, 'reclaim_cells_committed_applied': 150, 'gt_moves_recovered_from_rejected_applied': 102, 'gt_moves_dropped_from_accepted': 49, 'gt_bisect_splits': 108, 'gt_culprits_tabu': 68, 'gt_tabu_skipped': 32, 'bottleneck_rounds': 9, 'bottleneck_drivers_ranked': 10367, 'bottleneck_trials': 506, 'bottleneck_kept': 25, 'bottleneck_rejected_wns': 26, 'bottleneck_rejected_tns': 31}  | moves {'buffers_removed': 7, 'buffers_inserted': 487, 'resized': 1402, 'pins_swapped': 139, 'cloned': 70} vs baseline {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}
- nangate45/ibex: {'bottleneck_kept_first_pass': 30, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 20, 'reclaim_batches_tried': 8, 'reclaim_batches_rejected': 4, 'reclaim_cells_committed_applied': 19, 'gt_moves_recovered_from_rejected_applied': 6, 'gt_moves_dropped_from_accepted': 0, 'gt_bisect_splits': 3, 'gt_culprits_tabu': 1, 'gt_tabu_skipped': 0, 'bottleneck_rounds': 14, 'bottleneck_drivers_ranked': 10237, 'bottleneck_trials': 994, 'bottleneck_kept': 84, 'bottleneck_rejected_wns': 77, 'bottleneck_rejected_tns': 256}  | moves {'resized': 204, 'pins_swapped': 24, 'cloned': 11} vs baseline {'resized': 149, 'pins_swapped': 14, 'cloned': 9}
- nangate45/jpeg: {'bottleneck_kept_first_pass': 34, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 225, 'reclaim_batches_tried': 21, 'reclaim_batches_rejected': 6, 'reclaim_cells_committed_applied': 222, 'gt_moves_recovered_from_rejected_applied': 3, 'gt_moves_dropped_from_accepted': 0, 'gt_bisect_splits': 3, 'gt_culprits_tabu': 3, 'gt_tabu_skipped': 0, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 46657, 'bottleneck_trials': 1087, 'bottleneck_kept': 85, 'bottleneck_rejected_wns': 538, 'bottleneck_rejected_tns': 124}  | moves {'buffers_removed': 1, 'resized': 348, 'pins_swapped': 121, 'cloned': 1} vs baseline {'resized': 282, 'pins_swapped': 117}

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
| 1 | `sa23_sr[0]$_DFF_P_/D` | -0.023436 | -0.064183 | 15 | 7 | 63210004.0 | slow_slew | OAI33_X1@_15856_/ZN (slew 63210004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 2 | `sa23_sr[5]$_DFF_P_/D` | -0.022948 | -0.063612 | 16 | 7 | 61833004.0 | slow_slew | OAI33_X1@_16121_/ZN (slew 61833004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 3 | `sa23_sr[7]$_DFF_P_/D` | -0.02291 | None | 16 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X2@_13121_/ZN (slew 38508004.0) |
| 4 | `sa11_sr[3]$_DFF_P_/D` | -0.022166 | None | 14 | 5 | 52998000.0 | slow_slew | XOR2_X2@_16432_/Z (slew 52997004.0), AOI222_X2@_16838_/ZN (slew 46332004.0) |
| 5 | `sa10_sr[3]$_DFF_P_/D` | -0.02193 | None | 15 | 7 | 75224000.0 | slow_slew | OAI33_X1@_19597_/ZN (slew 75224000.0), XNOR2_X2@_14882_/ZN (slew 62025000.0) |
| 6 | `sa23_sr[4]$_DFF_P_/D` | -0.021501 | -0.067301 | 14 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X1@_13133_/ZN (slew 46299000.0) |
| 7 | `sa03_sr[7]$_DFF_P_/D` | -0.020641 | None | 13 | 22 | 64911004.0 | high_fanout slow_slew | XOR2_X2@_13680_/Z (slew 64911004.0), AOI221_X1@_13791_/ZN (slew 44726000.0) |
| 8 | `sa33_sr[3]$_DFF_P_/D` | -0.020417 | None | 16 | 6 | 54957000.0 | slow_slew | XNOR2_X2@_11702_/ZN (slew 54956000.0), AOI221_X2@_14665_/ZN (slew 47715004.0) |
| 9 | `sa01_sr[5]$_DFF_P_/D` | -0.019619 | None | 16 | 10 | 31823002.0 | high_fanout slow_slew | DFF_X1@sa31_sr[1]$_DFF_P_/Q (slew 31803002.0), XNOR2_X1@_12853_/ZN (slew 29612000.0) |
| 10 | `sa02_sr[7]$_DFF_P_/D` | -0.019434 | None | 13 | 11 | 48284004.0 | high_fanout slow_slew | AOI221_X1@_13371_/ZN (slew 48284004.0), XOR2_X2@_13263_/Z (slew 45853000.0) |

Tag histogram: slow_slew=40, io_constrained=20, high_fanout=7

vs reference: improved 15, regressed 0, new in worst list 3, gone 3
- improved `sa33_sr[3]$_DFF_P_/D`: -0.0258 -> -0.0204
- improved `sa11_sr[3]$_DFF_P_/D`: -0.0247 -> -0.0222
- improved `sa23_sr[0]$_DFF_P_/D`: -0.0242 -> -0.0234
- improved `sa23_sr[5]$_DFF_P_/D`: -0.0234 -> -0.0229
- improved `sa23_sr[7]$_DFF_P_/D`: -0.0233 -> -0.0229

### nangate45/ibex

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D` | -0.064864 | -0.192484 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 2 | `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D` | -0.064311 | -0.191003 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 3 | `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D` | -0.064228 | -0.190917 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 4 | `gen_regfile_ff.register_file_i.rf_reg[566]$_DFFE_PN0P_/D` | -0.064226 | -0.191195 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 5 | `gen_regfile_ff.register_file_i.rf_reg[694]$_DFFE_PN0P_/D` | -0.064136 | -0.190967 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 6 | `gen_regfile_ff.register_file_i.rf_reg[790]$_DFFE_PN0P_/D` | -0.063871 | -0.190903 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 7 | `gen_regfile_ff.register_file_i.rf_reg[918]$_DFFE_PN0P_/D` | -0.063836 | -0.190553 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 8 | `gen_regfile_ff.register_file_i.rf_reg[758]$_DFFE_PN0P_/D` | -0.063769 | -0.190743 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 9 | `gen_regfile_ff.register_file_i.rf_reg[726]$_DFFE_PN0P_/D` | -0.063646 | -0.190621 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 10 | `gen_regfile_ff.register_file_i.rf_reg[950]$_DFFE_PN0P_/D` | -0.063643 | -0.190384 | 35 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |

Tag histogram: slow_slew=61, high_fanout=60, deep_logic=40, io_constrained=40, near_zero=9

vs reference: improved 15, regressed 8, new in worst list 15, gone 15
- regressed `instr_addr_o[24]`: +0.0305 -> -0.0131
- regressed `instr_addr_o[22]`: +0.0001 -> -0.0060
- regressed `data_addr_o[31]`: +0.0321 -> +0.0174
- regressed `instr_addr_o[20]`: +0.0709 -> +0.0507
- regressed `instr_addr_o[12]`: +0.1280 -> +0.1006
- improved `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D`: -0.0784 -> -0.0649
- improved `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D`: -0.0778 -> -0.0643
- improved `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D`: -0.0777 -> -0.0642
- improved `instr_addr_o[31]`: -0.0573 -> -0.0511
- improved `instr_addr_o[30]`: -0.0522 -> -0.0221

### nangate45/jpeg

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.085302 | None | 22 | 15 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114238_/S (slew 27197000.0) |
| 2 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[15]$_DFFE_PP_/D` | -0.084674 | None | 20 | 15 | 40669004.0 | deep_logic high_fanout slow_slew | HA_X1@_115122_/S (slew 40669004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 3 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D` | -0.083632 | -0.111903 | 22 | 17 | 39042000.0 | deep_logic high_fanout slow_slew | FA_X1@_109354_/S (slew 39042000.0), HA_X1@_115805_/S (slew 37304000.0) |
| 4 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.08352 | None | 21 | 15 | 39442000.0 | deep_logic high_fanout slow_slew | OAI221_X1@_095447_/ZN (slew 39442000.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 5 | `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.082579 | None | 22 | 9 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114253_/S (slew 34149000.0) |
| 6 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.082437 | None | 22 | 11 | 36709000.0 | deep_logic high_fanout slow_slew | OAI221_X1@_102791_/ZN (slew 36709000.0), AOI21_X1@_102809_/ZN (slew 29170002.0) |
| 7 | `fdct_zigzag.dct_mod.dct_block_6.dct_unit_6.macu.mult_res[16]$_DFFE_PP_/D` | -0.08228 | None | 20 | 34 | 37642000.0 | deep_logic high_fanout slow_slew | NOR3_X1@_098208_/ZN (slew 37642000.0), HA_X1@_114368_/S (slew 33179000.0) |
| 8 | `fdct_zigzag.dct_mod.dct_block_6.dct_unit_2.macu.mult_res[17]$_DFFE_PP_/D` | -0.08161 | None | 19 | 34 | 49045000.0 | deep_logic high_fanout slow_slew | HA_X1@_112926_/S (slew 49045000.0), OAI221_X1@_100271_/ZN (slew 36012004.0) |
| 9 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.081596 | None | 23 | 17 | 38575004.0 | deep_logic high_fanout slow_slew | HA_X1@_115070_/S (slew 38575004.0), AOI21_X1@_081689_/ZN (slew 34703004.0) |
| 10 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D` | -0.08142 | None | 23 | 17 | 38575004.0 | deep_logic high_fanout slow_slew | HA_X1@_115070_/S (slew 38575004.0), AOI21_X1@_081689_/ZN (slew 34703004.0) |

Tag histogram: slow_slew=60, high_fanout=40, io_constrained=40, deep_logic=20

vs reference: improved 7, regressed 2, new in worst list 8, gone 8
- regressed `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0825 -> -0.0826
- regressed `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D`: -0.0819 -> -0.0824
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0866 -> -0.0806
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_7.macu.mult_res[16]$_DFFE_PP_/D`: -0.0835 -> -0.0788
- improved `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0831 -> -0.0816
- improved `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D`: -0.0829 -> -0.0814
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_6.macu.mult_res[16]$_DFFE_PP_/D`: -0.0823 -> -0.0823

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
```
