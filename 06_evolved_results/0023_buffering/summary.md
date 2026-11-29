# Candidate `0023_buffering`

tier A, variant `stressed`, replicates 1, evaluated 2026-11-29T22:23:08Z

## Verdict vs champion

```
ACCEPT  score=+0.00088
  nangate45/gcd      WNS -0.0218 -> -0.0218 ns  TNS -0.338 -> -0.338 ns  score +0.00000
  nangate45/aes      WNS -0.0234 -> -0.0222 ns  TNS -0.963 -> -0.942 ns  score +0.00088
  nangate45/ibex     WNS -0.0649 -> -0.0552 ns  TNS -28.942 -> -24.601 ns  score +0.00265
  nangate45/jpeg     WNS -0.0853 -> -0.0853 ns  TNS -30.235 -> -30.156 ns  score +0.00000
```

## Verdict vs baseline (stock OpenROAD)

```
ACCEPT  score=+0.00399
  nangate45/gcd      WNS -0.0234 -> -0.0218 ns  TNS -0.475 -> -0.338 ns  score +0.00458
  nangate45/aes      WNS -0.0258 -> -0.0222 ns  TNS -1.141 -> -0.942 ns  score +0.00261
  nangate45/ibex     WNS -0.0794 -> -0.0552 ns  TNS -65.665 -> -24.601 ns  score +0.00799
  nangate45/jpeg     WNS -0.0866 -> -0.0853 ns  TNS -32.403 -> -30.156 ns  score +0.00079
```

## Did the new logic run? (RSZ_EVOLVE counters per design)

- nangate45/gcd: {'shield_drivers_ranked': 40, 'shield_alternatives_tried': 21, 'shield_rejected_wns': 21, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 0, 'shield_buffers_applied': 0, 'bottleneck_kept_first_pass': 17, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 10, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 10, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 1773, 'bottleneck_trials': 713, 'bottleneck_kept': 23, 'bottleneck_rejected_wns': 74, 'bottleneck_rejected_tns': 89}  | moves {'resized': 42, 'pins_swapped': 4} vs baseline {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: {'shield_drivers_ranked': 40, 'shield_alternatives_tried': 51, 'shield_rejected_wns': 41, 'shield_rejected_endpoint': 6, 'shield_rejected_tns': 1, 'shield_buffers_applied': 3, 'bottleneck_kept_first_pass': 22, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 245, 'reclaim_batches_tried': 232, 'reclaim_batches_rejected': 213, 'reclaim_cells_committed_applied': 140, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 12617, 'bottleneck_trials': 615, 'bottleneck_kept': 27, 'bottleneck_rejected_wns': 24, 'bottleneck_rejected_tns': 42}  | moves {'buffers_removed': 7, 'buffers_inserted': 487, 'resized': 1411, 'pins_swapped': 141, 'cloned': 70} vs baseline {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}
- nangate45/ibex: {'shield_drivers_ranked': 40, 'shield_alternatives_tried': 21, 'shield_rejected_wns': 9, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 10, 'shield_buffers_applied': 2, 'bottleneck_kept_first_pass': 30, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 20, 'reclaim_batches_tried': 8, 'reclaim_batches_rejected': 4, 'reclaim_cells_committed_applied': 19, 'bottleneck_rounds': 19, 'bottleneck_drivers_ranked': 13931, 'bottleneck_trials': 1332, 'bottleneck_kept': 109, 'bottleneck_rejected_wns': 88, 'bottleneck_rejected_tns': 343}  | moves {'buffers_inserted': 91, 'resized': 205, 'pins_swapped': 29, 'cloned': 11} vs baseline {'resized': 149, 'pins_swapped': 14, 'cloned': 9}
- nangate45/jpeg: {'shield_drivers_ranked': 40, 'shield_alternatives_tried': 99, 'shield_rejected_wns': 67, 'shield_rejected_endpoint': 18, 'shield_rejected_tns': 10, 'shield_buffers_applied': 4, 'bottleneck_kept_first_pass': 34, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 225, 'reclaim_batches_tried': 21, 'reclaim_batches_rejected': 6, 'reclaim_cells_committed_applied': 222, 'bottleneck_rounds': 13, 'bottleneck_drivers_ranked': 55264, 'bottleneck_trials': 1305, 'bottleneck_kept': 87, 'bottleneck_rejected_wns': 653, 'bottleneck_rejected_tns': 154}  | moves {'buffers_removed': 1, 'resized': 351, 'pins_swapped': 121, 'cloned': 1} vs baseline {'resized': 282, 'pins_swapped': 117}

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
| 1 | `sa10_sr[3]$_DFF_P_/D` | -0.022153 | None | 15 | 7 | 75224000.0 | slow_slew | OAI33_X1@_19597_/ZN (slew 75224000.0), XNOR2_X2@_14882_/ZN (slew 62025000.0) |
| 2 | `sa23_sr[0]$_DFF_P_/D` | -0.021838 | -0.064183 | 15 | 7 | 63210004.0 | slow_slew | OAI33_X1@_15856_/ZN (slew 63210004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 3 | `sa02_sr[7]$_DFF_P_/D` | -0.02147 | None | 13 | 11 | 48284004.0 | high_fanout slow_slew | AOI221_X1@_13371_/ZN (slew 48284004.0), XOR2_X2@_13263_/Z (slew 47650000.0) |
| 4 | `sa23_sr[5]$_DFF_P_/D` | -0.021209 | -0.063612 | 16 | 7 | 61833004.0 | slow_slew | OAI33_X1@_16121_/ZN (slew 61833004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 5 | `sa23_sr[7]$_DFF_P_/D` | -0.021166 | None | 16 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X2@_13121_/ZN (slew 38074004.0) |
| 6 | `sa11_sr[3]$_DFF_P_/D` | -0.021047 | None | 14 | 5 | 52198000.0 | slow_slew | XOR2_X2@_16432_/Z (slew 52198000.0), AOI222_X2@_16838_/ZN (slew 46332004.0) |
| 7 | `sa03_sr[7]$_DFF_P_/D` | -0.020641 | None | 13 | 22 | 64911004.0 | high_fanout slow_slew | XOR2_X2@_13680_/Z (slew 64911004.0), AOI221_X1@_13791_/ZN (slew 44726000.0) |
| 8 | `sa33_sr[3]$_DFF_P_/D` | -0.020417 | None | 16 | 6 | 54957000.0 | slow_slew | XNOR2_X2@_11702_/ZN (slew 54956000.0), AOI221_X2@_14665_/ZN (slew 47715004.0) |
| 9 | `sa23_sr[4]$_DFF_P_/D` | -0.019903 | -0.067301 | 14 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X1@_13133_/ZN (slew 46299000.0) |
| 10 | `sa31_sr[3]$_DFF_P_/D` | -0.018832 | -0.076926 | 15 | 5 | 44625000.0 | slow_slew | XNOR2_X2@_11966_/ZN (slew 44583000.0), AOI221_X2@_15639_/ZN (slew 37495000.0) |

Tag histogram: slow_slew=40, io_constrained=20, high_fanout=7

vs reference: improved 15, regressed 1, new in worst list 3, gone 3
- regressed `sa02_sr[7]$_DFF_P_/D`: -0.0211 -> -0.0215
- improved `sa33_sr[3]$_DFF_P_/D`: -0.0258 -> -0.0204
- improved `sa11_sr[3]$_DFF_P_/D`: -0.0247 -> -0.0210
- improved `sa23_sr[0]$_DFF_P_/D`: -0.0242 -> -0.0218
- improved `sa23_sr[5]$_DFF_P_/D`: -0.0234 -> -0.0212
- improved `sa23_sr[7]$_DFF_P_/D`: -0.0233 -> -0.0212

### nangate45/ibex

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `gen_regfile_ff.register_file_i.rf_reg[703]$_DFFE_PN0P_/D` | -0.055166 | None | 33 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), AOI221_X2@_22445_/ZN (slew 54981004.0) |
| 2 | `gen_regfile_ff.register_file_i.rf_reg[982]$_DFFE_PN0P_/D` | -0.055103 | -0.192484 | 39 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 3 | `gen_regfile_ff.register_file_i.rf_reg[607]$_DFFE_PN0P_/D` | -0.054775 | None | 33 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), AOI221_X2@_22445_/ZN (slew 54981004.0) |
| 4 | `gen_regfile_ff.register_file_i.rf_reg[854]$_DFFE_PN0P_/D` | -0.05455 | -0.191003 | 39 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 5 | `gen_regfile_ff.register_file_i.rf_reg[831]$_DFFE_PN0P_/D` | -0.054507 | None | 33 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), AOI221_X2@_22445_/ZN (slew 54981004.0) |
| 6 | `gen_regfile_ff.register_file_i.rf_reg[895]$_DFFE_PN0P_/D` | -0.054474 | None | 33 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), AOI221_X2@_22445_/ZN (slew 54981004.0) |
| 7 | `gen_regfile_ff.register_file_i.rf_reg[799]$_DFFE_PN0P_/D` | -0.054473 | None | 33 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), AOI221_X2@_22445_/ZN (slew 54981004.0) |
| 8 | `gen_regfile_ff.register_file_i.rf_reg[662]$_DFFE_PN0P_/D` | -0.054467 | -0.190917 | 39 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |
| 9 | `gen_regfile_ff.register_file_i.rf_reg[191]$_DFFE_PN0P_/D` | -0.054466 | None | 33 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), AOI221_X2@_22445_/ZN (slew 54981004.0) |
| 10 | `gen_regfile_ff.register_file_i.rf_reg[566]$_DFFE_PN0P_/D` | -0.054464 | -0.191195 | 39 | 943 | 2087753088.0 | deep_logic high_fanout slow_slew | AND2_X1@_26153_/ZN (slew 2087753088.0), NOR3_X1@_20302_/ZN (slew 73609008.0) |

Tag histogram: slow_slew=61, high_fanout=60, deep_logic=40, io_constrained=40, near_zero=9

vs reference: improved 15, regressed 8, new in worst list 6, gone 6
- regressed `instr_addr_o[24]`: +0.0305 -> -0.0130
- regressed `instr_addr_o[27]`: +0.0217 -> +0.0179
- regressed `data_addr_o[31]`: +0.0321 -> +0.0216
- regressed `instr_addr_o[20]`: +0.0709 -> +0.0507
- regressed `instr_addr_o[25]`: +0.0931 -> +0.0924
- improved `gen_regfile_ff.register_file_i.rf_reg[703]$_DFFE_PN0P_/D`: -0.0794 -> -0.0552
- improved `gen_regfile_ff.register_file_i.rf_reg[607]$_DFFE_PN0P_/D`: -0.0790 -> -0.0548
- improved `gen_regfile_ff.register_file_i.rf_reg[831]$_DFFE_PN0P_/D`: -0.0788 -> -0.0545
- improved `gen_regfile_ff.register_file_i.rf_reg[799]$_DFFE_PN0P_/D`: -0.0788 -> -0.0545
- improved `gen_regfile_ff.register_file_i.rf_reg[895]$_DFFE_PN0P_/D`: -0.0787 -> -0.0545

### nangate45/jpeg

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.085302 | None | 22 | 15 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114238_/S (slew 27197000.0) |
| 2 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[15]$_DFFE_PP_/D` | -0.084674 | None | 20 | 15 | 40669004.0 | deep_logic high_fanout slow_slew | HA_X1@_115122_/S (slew 40669004.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 3 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_2.macu.mult_res[18]$_DFFE_PP_/D` | -0.083632 | -0.111903 | 22 | 17 | 39042000.0 | deep_logic high_fanout slow_slew | FA_X1@_109354_/S (slew 39042000.0), HA_X1@_115805_/S (slew 37304000.0) |
| 4 | `fdct_zigzag.dct_mod.dct_block_5.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.08352 | None | 21 | 15 | 39442000.0 | deep_logic high_fanout slow_slew | OAI221_X1@_095447_/ZN (slew 39442000.0), DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0) |
| 5 | `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.082579 | None | 22 | 9 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114253_/S (slew 34149000.0) |
| 6 | `fdct_zigzag.dct_mod.dct_block_3.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D` | -0.082472 | None | 20 | 15 | 36248000.0 | deep_logic high_fanout slow_slew | DFFR_X2@fdct_zigzag.dct_mod.ddin[8]$_DFFE_PN0P_/Q (slew 36226000.0), HA_X1@_114848_/S (slew 35133000.0) |
| 7 | `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D` | -0.082437 | None | 22 | 11 | 36709000.0 | deep_logic high_fanout slow_slew | OAI221_X1@_102791_/ZN (slew 36709000.0), AOI21_X1@_102809_/ZN (slew 29170002.0) |
| 8 | `fdct_zigzag.dct_mod.dct_block_6.dct_unit_6.macu.mult_res[16]$_DFFE_PP_/D` | -0.08228 | None | 20 | 34 | 37642000.0 | deep_logic high_fanout slow_slew | NOR3_X1@_098208_/ZN (slew 37642000.0), HA_X1@_114368_/S (slew 33179000.0) |
| 9 | `fdct_zigzag.dct_mod.dct_block_6.dct_unit_2.macu.mult_res[17]$_DFFE_PP_/D` | -0.08161 | None | 19 | 34 | 49045000.0 | deep_logic high_fanout slow_slew | HA_X1@_112926_/S (slew 49045000.0), OAI221_X1@_100271_/ZN (slew 36012004.0) |
| 10 | `fdct_zigzag.dct_mod.dct_block_1.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D` | -0.081596 | None | 23 | 17 | 38575004.0 | deep_logic high_fanout slow_slew | HA_X1@_115070_/S (slew 38575004.0), AOI21_X1@_081689_/ZN (slew 34703004.0) |

Tag histogram: slow_slew=60, high_fanout=40, io_constrained=40, deep_logic=20

vs reference: improved 6, regressed 3, new in worst list 8, gone 8
- regressed `fdct_zigzag.dct_mod.dct_block_2.dct_unit_2.macu.mult_res[16]$_DFFE_PP_/D`: -0.0825 -> -0.0826
- regressed `fdct_zigzag.dct_mod.dct_block_3.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0809 -> -0.0825
- regressed `fdct_zigzag.dct_mod.dct_block_7.dct_unit_4.macu.mult_res[17]$_DFFE_PP_/D`: -0.0819 -> -0.0824
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_4.macu.mult_res[18]$_DFFE_PP_/D`: -0.0866 -> -0.0806
- improved `fdct_zigzag.dct_mod.dct_block_6.dct_unit_7.macu.mult_res[16]$_DFFE_PP_/D`: -0.0835 -> -0.0795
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
