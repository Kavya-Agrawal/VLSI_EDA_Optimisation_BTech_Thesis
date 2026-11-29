# Candidate `0021_sizing`

tier A, variant `stressed`, replicates 1, evaluated 2026-11-29T22:05:52Z

## Verdict vs champion

```
REJECT  score=+0.00037
  nangate45/gcd      WNS -0.0218 -> -0.0214 ns  TNS -0.338 -> -0.320 ns  score +0.00089
  nangate45/aes      WNS -0.0234 -> -0.0234 ns  TNS -0.963 -> -0.760 ns  score +0.00011
  nangate45/ibex     WNS -0.0649 -> -0.0594 ns  TNS -28.942 -> -17.514 ns  score +0.00190
  nangate45/jpeg     WNS -0.0853 -> -0.0882 ns  TNS -30.235 -> -29.297 ns  score -0.00142
  ! nangate45/jpeg: regresses -0.00142 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
```

## Verdict vs baseline (stock OpenROAD)

```
ACCEPT  score=+0.00348
  nangate45/gcd      WNS -0.0234 -> -0.0214 ns  TNS -0.475 -> -0.320 ns  score +0.00547
  nangate45/aes      WNS -0.0258 -> -0.0234 ns  TNS -1.141 -> -0.760 ns  score +0.00184
  nangate45/ibex     WNS -0.0794 -> -0.0594 ns  TNS -65.665 -> -17.514 ns  score +0.00724
  nangate45/jpeg     WNS -0.0866 -> -0.0882 ns  TNS -32.403 -> -29.297 ns  score -0.00063
```

## Did the new logic run? (RSZ_EVOLVE counters per design)

- nangate45/gcd: {'bottleneck_kept_first_pass': 17, 'sens_rounds': 3, 'sens_cells_ranked': 150, 'sens_batches_tried': 268, 'sens_batches_rejected': 257, 'sens_committed_applied': 14, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 10, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 10, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 1773, 'bottleneck_trials': 713, 'bottleneck_kept': 23, 'bottleneck_rejected_wns': 74, 'bottleneck_rejected_tns': 89}  | moves {'resized': 42, 'pins_swapped': 4} vs baseline {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: {'bottleneck_kept_first_pass': 22, 'sens_rounds': 3, 'sens_cells_ranked': 1466, 'sens_batches_tried': 360, 'sens_batches_rejected': 313, 'sens_committed_applied': 64, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 245, 'reclaim_batches_tried': 232, 'reclaim_batches_rejected': 213, 'reclaim_cells_committed_applied': 140, 'bottleneck_rounds': 9, 'bottleneck_drivers_ranked': 10357, 'bottleneck_trials': 504, 'bottleneck_kept': 25, 'bottleneck_rejected_wns': 21, 'bottleneck_rejected_tns': 34}  | moves {'buffers_removed': 7, 'buffers_inserted': 487, 'resized': 1380, 'pins_swapped': 137, 'cloned': 70} vs baseline {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}
- nangate45/ibex: {'bottleneck_kept_first_pass': 30, 'sens_rounds': 3, 'sens_cells_ranked': 1536, 'sens_batches_tried': 360, 'sens_batches_rejected': 301, 'sens_committed_applied': 105, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 20, 'reclaim_batches_tried': 8, 'reclaim_batches_rejected': 4, 'reclaim_cells_committed_applied': 19, 'bottleneck_rounds': 14, 'bottleneck_drivers_ranked': 10237, 'bottleneck_trials': 994, 'bottleneck_kept': 84, 'bottleneck_rejected_wns': 77, 'bottleneck_rejected_tns': 256}  | moves {'resized': 191, 'pins_swapped': 23, 'cloned': 11} vs baseline {'resized': 149, 'pins_swapped': 14, 'cloned': 9}
- nangate45/jpeg: {'bottleneck_kept_first_pass': 34, 'sens_rounds': 3, 'sens_cells_ranked': 1536, 'sens_batches_tried': 360, 'sens_batches_rejected': 270, 'sens_committed_applied': 253, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 225, 'reclaim_batches_tried': 21, 'reclaim_batches_rejected': 6, 'reclaim_cells_committed_applied': 222, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 46657, 'bottleneck_trials': 1087, 'bottleneck_kept': 85, 'bottleneck_rejected_wns': 538, 'bottleneck_rejected_tns': 124}  | moves {'buffers_removed': 1, 'resized': 328, 'pins_swapped': 126, 'cloned': 1} vs baseline {'resized': 282, 'pins_swapped': 117}

## Worst paths after repair (candidate)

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
