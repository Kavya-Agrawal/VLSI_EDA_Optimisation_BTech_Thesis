# Candidate `0027_buffering`

tier A, variant `stressed`, replicates 1, evaluated 2026-12-01T14:32:12Z

## Verdict vs champion

```
REJECT  score=-0.00227
  nangate45/gcd      WNS -0.0218 -> -0.0218 ns  TNS -0.338 -> -0.338 ns  score +0.00000
  nangate45/aes      WNS -0.0222 -> -0.0316 ns  TNS -0.942 -> -1.356 ns  score -0.00906
  nangate45/ibex     WNS -0.0552 -> -0.0552 ns  TNS -24.601 -> -24.601 ns  score +0.00000
  nangate45/jpeg     WNS -0.0853 -> -0.0853 ns  TNS -30.156 -> -30.156 ns  score +0.00000
  ! nangate45/aes: WNS worse than reference by 1.28% of the period (limit 0.50%)
  ! nangate45/aes: regresses -0.00906 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
  ! score -0.00227 below required gain +0.00030
```

## Verdict vs baseline (stock OpenROAD)

```
ACCEPT  score=+0.00239
  nangate45/gcd      WNS -0.0234 -> -0.0218 ns  TNS -0.475 -> -0.338 ns  score +0.00438
  nangate45/aes      WNS -0.0258 -> -0.0316 ns  TNS -1.141 -> -1.356 ns  score -0.00550
  nangate45/ibex     WNS -0.0794 -> -0.0552 ns  TNS -65.665 -> -24.601 ns  score +0.00969
  nangate45/jpeg     WNS -0.0866 -> -0.0853 ns  TNS -32.403 -> -30.156 ns  score +0.00101
```

## Did the new logic run? (RSZ_EVOLVE counters per design)

- nangate45/gcd: {'decomp_drivers_examined': 35, 'decomp_equicritical': 21, 'decomp_trees_committed': 21, 'decomp_buffers_inserted': 63, 'decomp_trees_applied': 0, 'decomp_buffers_applied': 0, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 21, 'shield_rejected_wns': 21, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 0, 'shield_buffers_applied': 0, 'bottleneck_kept_first_pass': 17, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 10, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 10, 'bottleneck_rounds': 11, 'bottleneck_drivers_ranked': 1773, 'bottleneck_trials': 724, 'bottleneck_kept': 23, 'bottleneck_rejected_wns': 85, 'bottleneck_rejected_tns': 89}  | moves {'resized': 42, 'pins_swapped': 4} vs baseline {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: {'decomp_drivers_examined': 455, 'decomp_equicritical': 5, 'decomp_trees_committed': 5, 'decomp_buffers_inserted': 15, 'decomp_trees_applied': 5, 'decomp_buffers_applied': 15, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 48, 'shield_rejected_wns': 42, 'shield_rejected_endpoint': 5, 'shield_rejected_tns': 0, 'shield_buffers_applied': 1, 'bottleneck_kept_first_pass': 17, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 247, 'reclaim_batches_tried': 200, 'reclaim_batches_rejected': 173, 'reclaim_cells_committed_applied': 166, 'bottleneck_rounds': 12, 'bottleneck_drivers_ranked': 17235, 'bottleneck_trials': 727, 'bottleneck_kept': 28, 'bottleneck_rejected_wns': 45, 'bottleneck_rejected_tns': 86}  | moves {'buffers_removed': 3, 'buffers_inserted': 395, 'resized': 1219, 'pins_swapped': 144, 'cloned': 54} vs baseline {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}
- nangate45/ibex: {'decomp_drivers_examined': 300, 'decomp_equicritical': 39, 'decomp_trees_committed': 39, 'decomp_buffers_inserted': 117, 'decomp_trees_applied': 0, 'decomp_buffers_applied': 0, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 21, 'shield_rejected_wns': 9, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 10, 'shield_buffers_applied': 2, 'bottleneck_kept_first_pass': 30, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 20, 'reclaim_batches_tried': 8, 'reclaim_batches_rejected': 4, 'reclaim_cells_committed_applied': 19, 'bottleneck_rounds': 19, 'bottleneck_drivers_ranked': 13931, 'bottleneck_trials': 1336, 'bottleneck_kept': 109, 'bottleneck_rejected_wns': 89, 'bottleneck_rejected_tns': 346}  | moves {'buffers_inserted': 91, 'resized': 205, 'pins_swapped': 29, 'cloned': 11} vs baseline {'resized': 149, 'pins_swapped': 14, 'cloned': 9}
- nangate45/jpeg: {'decomp_drivers_examined': 446, 'decomp_equicritical': 0, 'decomp_trees_committed': 0, 'decomp_buffers_inserted': 0, 'decomp_trees_applied': 0, 'decomp_buffers_applied': 0, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 99, 'shield_rejected_wns': 67, 'shield_rejected_endpoint': 18, 'shield_rejected_tns': 10, 'shield_buffers_applied': 4, 'bottleneck_kept_first_pass': 34, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 225, 'reclaim_batches_tried': 21, 'reclaim_batches_rejected': 6, 'reclaim_cells_committed_applied': 222, 'bottleneck_rounds': 13, 'bottleneck_drivers_ranked': 55264, 'bottleneck_trials': 1305, 'bottleneck_kept': 87, 'bottleneck_rejected_wns': 653, 'bottleneck_rejected_tns': 154}  | moves {'buffers_removed': 1, 'resized': 351, 'pins_swapped': 121, 'cloned': 1} vs baseline {'resized': 282, 'pins_swapped': 117}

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
| 1 | `sa23_sr[0]$_DFF_P_/D` | -0.031565 | -0.064183 | 16 | 9 | 63057000.0 | high_fanout slow_slew | OAI33_X1@_15856_/ZN (slew 63057000.0), XOR2_X2@_13069_/Z (slew 44458004.0) |
| 2 | `sa23_sr[4]$_DFF_P_/D` | -0.028983 | -0.067301 | 13 | 16 | 44459000.0 | high_fanout slow_slew | XOR2_X2@_13069_/Z (slew 44458004.0), OAI222_X1@_16077_/ZN (slew 43174000.0) |
| 3 | `sa23_sr[6]$_DFF_P_/D` | -0.027862 | None | 16 | 5 | 44459000.0 | slow_slew | XOR2_X2@_13069_/Z (slew 44458004.0), AOI221_X1@_16154_/ZN (slew 42610004.0) |
| 4 | `sa01_sr[7]$_DFF_P_/D` | -0.027086 | None | 15 | 3 | 42724000.0 | slow_slew | XOR2_X2@_12858_/Z (slew 42723000.0), DFF_X1@sa21_sr[1]$_DFF_P_/Q (slew 34708000.0) |
| 5 | `sa11_sr[3]$_DFF_P_/D` | -0.023505 | None | 15 | 6 | 63928004.0 | slow_slew | XNOR2_X2@_16429_/ZN (slew 63927004.0), AOI222_X1@_16833_/ZN (slew 52360000.0) |
| 6 | `sa23_sr[5]$_DFF_P_/D` | -0.023477 | -0.063612 | 15 | 9 | 44459000.0 | high_fanout slow_slew | XOR2_X2@_13069_/Z (slew 44458004.0), OAI221_X1@_16131_/ZN (slew 40596000.0) |
| 7 | `sa01_sr[5]$_DFF_P_/D` | -0.023013 | None | 17 | 9 | 42725000.0 | high_fanout slow_slew | XOR2_X2@_12858_/Z (slew 42723000.0), AOI221_X1@_19293_/ZN (slew 41777000.0) |
| 8 | `sa30_sr[6]$_DFF_P_/D` | -0.022584 | None | 15 | 8 | 66377000.0 | high_fanout slow_slew | XNOR2_X2@_22496_/ZN (slew 66373000.0), AOI221_X1@_20312_/ZN (slew 43427004.0) |
| 9 | `sa32_sr[5]$_DFF_P_/D` | -0.022092 | None | 15 | 9 | 51008004.0 | high_fanout slow_slew | AOI221_X1@_17722_/ZN (slew 51008004.0), XOR2_X2@_13926_/Z (slew 42889000.0) |
| 10 | `sa32_sr[4]$_DFF_P_/D` | -0.020945 | None | 16 | 9 | 42889000.0 | high_fanout slow_slew | XOR2_X2@_13926_/Z (slew 42889000.0), AOI221_X1@_17669_/ZN (slew 42096000.0) |

Tag histogram: slow_slew=40, io_constrained=20, high_fanout=11

vs reference: improved 7, regressed 5, new in worst list 8, gone 8
- regressed `sa23_sr[0]$_DFF_P_/D`: -0.0242 -> -0.0316
- regressed `sa23_sr[4]$_DFF_P_/D`: -0.0219 -> -0.0290
- regressed `sa23_sr[6]$_DFF_P_/D`: -0.0218 -> -0.0279
- regressed `sa23_sr[5]$_DFF_P_/D`: -0.0234 -> -0.0235
- regressed `sa31_sr[3]$_DFF_P_/D`: -0.0190 -> -0.0206
- improved `sa33_sr[3]$_DFF_P_/D`: -0.0258 -> -0.0208
- improved `sa11_sr[3]$_DFF_P_/D`: -0.0247 -> -0.0235
- improved `sa01_sr[5]$_DFF_P_/D`: -0.0231 -> -0.0230
- improved `sa10_sr[3]$_DFF_P_/D`: -0.0227 -> -0.0174
- improved `sa02_sr[7]$_DFF_P_/D`: -0.0211 -> -0.0189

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
