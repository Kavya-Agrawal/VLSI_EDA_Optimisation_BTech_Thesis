# Candidate `0024_sizing`

tier A, variant `stressed`, replicates 1, evaluated 2026-11-29T22:54:22Z

## Verdict vs champion

```
REJECT  score=-0.00102
  nangate45/gcd      WNS -0.0218 -> -0.0232 ns  TNS -0.338 -> -0.351 ns  score -0.00209
  nangate45/aes      WNS -0.0222 -> -0.0222 ns  TNS -0.942 -> -0.840 ns  score +0.00006
  ! nangate45/ibex: candidate evaluation failed (timeout)
  ! nangate45/jpeg: candidate evaluation failed (timeout)
  ! nangate45/gcd: regresses -0.00209 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
  ! score -0.00102 below required gain +0.00030
```

## Verdict vs baseline (stock OpenROAD)

```
REJECT  score=+0.00258
  nangate45/gcd      WNS -0.0234 -> -0.0232 ns  TNS -0.475 -> -0.351 ns  score +0.00249
  nangate45/aes      WNS -0.0258 -> -0.0222 ns  TNS -1.141 -> -0.840 ns  score +0.00266
  ! nangate45/ibex: candidate evaluation failed (timeout)
  ! nangate45/jpeg: candidate evaluation failed (timeout)
```

## Did the new logic run? (RSZ_EVOLVE counters per design)

- nangate45/gcd: {'lr_cells_ranked': 97, 'lr_batches_tried': 61, 'lr_rejected_wns': 17, 'lr_rejected_guard': 21, 'lr_rejected_price': 17, 'lr_cells_committed_applied': 7, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 21, 'shield_rejected_wns': 21, 'shield_rejected_endpoint': 0, 'shield_rejected_tns': 0, 'shield_buffers_applied': 0, 'bottleneck_kept_first_pass': 17, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 10, 'reclaim_batches_tried': 2, 'reclaim_batches_rejected': 0, 'reclaim_cells_committed_applied': 10, 'bottleneck_rounds': 12, 'bottleneck_drivers_ranked': 1895, 'bottleneck_trials': 777, 'bottleneck_kept': 23, 'bottleneck_rejected_wns': 83, 'bottleneck_rejected_tns': 94}  | moves {'resized': 42, 'pins_swapped': 4} vs baseline {'resized': 24, 'pins_swapped': 1}
- nangate45/aes: {'lr_cells_ranked': 4153, 'lr_batches_tried': 92, 'lr_rejected_wns': 74, 'lr_rejected_guard': 3, 'lr_rejected_price': 3, 'lr_cells_committed_applied': 15, 'shield_drivers_ranked': 40, 'shield_alternatives_tried': 51, 'shield_rejected_wns': 41, 'shield_rejected_endpoint': 6, 'shield_rejected_tns': 1, 'shield_buffers_applied': 3, 'bottleneck_kept_first_pass': 22, 'reclaim_cycles': 2, 'reclaim_cells_ranked': 245, 'reclaim_batches_tried': 232, 'reclaim_batches_rejected': 213, 'reclaim_cells_committed_applied': 140, 'bottleneck_rounds': 16, 'bottleneck_drivers_ranked': 18141, 'bottleneck_trials': 899, 'bottleneck_kept': 35, 'bottleneck_rejected_wns': 45, 'bottleneck_rejected_tns': 55}  | moves {'buffers_removed': 7, 'buffers_inserted': 489, 'resized': 1411, 'pins_swapped': 145, 'cloned': 70} vs baseline {'buffers_removed': 7, 'buffers_inserted': 481, 'resized': 1388, 'pins_swapped': 132, 'cloned': 70}

## Worst paths after repair (candidate)

### nangate45/gcd

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `dpath.a_reg.out[4]$_DFFE_PP_/D` | -0.023217 | -0.024712 | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 2 | `dpath.a_reg.out[5]$_DFFE_PP_/D` | -0.021369 | -0.023594 | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 3 | `dpath.a_reg.out[9]$_DFFE_PP_/D` | -0.021037 | -0.022439 | 14 | 5 | 26242000.0 | slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 4 | `dpath.a_reg.out[1]$_DFFE_PP_/D` | -0.020921 | -0.021732 | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 5 | `dpath.a_reg.out[3]$_DFFE_PP_/D` | -0.020726 | -0.022508 | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 6 | `dpath.a_reg.out[6]$_DFFE_PP_/D` | -0.020643 | -0.023613 | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 7 | `dpath.a_reg.out[2]$_DFFE_PP_/D` | -0.019878 | -0.021079 | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 8 | `dpath.a_reg.out[0]$_DFFE_PP_/D` | -0.019367 | None | 14 | 5 | 26242000.0 | slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 9 | `dpath.a_reg.out[8]$_DFFE_PP_/D` | -0.019289 | -0.022223 | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |
| 10 | `dpath.a_reg.out[7]$_DFFE_PP_/D` | -0.019086 | None | 14 | 8 | 26242000.0 | high_fanout slow_slew | DFF_X1@dpath.a_reg.out[5]$_DFFE_PP_/Q (slew 26242000.0), AOI21_X4@_604_/ZN (slew 21531002.0) |

Tag histogram: slow_slew=38, io_constrained=18, high_fanout=12, near_zero=11

vs reference: improved 15, regressed 12, new in worst list 3, gone 3
- regressed `dpath.a_reg.out[4]$_DFFE_PP_/D`: -0.0226 -> -0.0232
- regressed `dpath.a_reg.out[9]$_DFFE_PP_/D`: -0.0204 -> -0.0210
- regressed `dpath.a_reg.out[3]$_DFFE_PP_/D`: -0.0198 -> -0.0207
- regressed `dpath.a_reg.out[0]$_DFFE_PP_/D`: -0.0188 -> -0.0194
- regressed `dpath.a_reg.out[14]$_DFFE_PP_/D`: -0.0165 -> -0.0168
- improved `dpath.a_reg.out[5]$_DFFE_PP_/D`: -0.0234 -> -0.0214
- improved `dpath.a_reg.out[6]$_DFFE_PP_/D`: -0.0218 -> -0.0206
- improved `dpath.a_reg.out[12]$_DFFE_PP_/D`: -0.0213 -> -0.0189
- improved `dpath.a_reg.out[10]$_DFFE_PP_/D`: -0.0211 -> -0.0179
- improved `dpath.a_reg.out[1]$_DFFE_PP_/D`: -0.0209 -> -0.0209

### nangate45/aes

| # | endpoint | slack (ns) | pre-repair | stages | max fanout | worst slew | tags | worst drivers |
|---|---|---|---|---|---|---|---|---|
| 1 | `sa10_sr[3]$_DFF_P_/D` | -0.022153 | None | 15 | 7 | 75224000.0 | slow_slew | OAI33_X1@_19597_/ZN (slew 75224000.0), XNOR2_X2@_14882_/ZN (slew 62025000.0) |
| 2 | `sa23_sr[0]$_DFF_P_/D` | -0.021841 | -0.064183 | 15 | 7 | 63210004.0 | slow_slew | OAI33_X1@_15856_/ZN (slew 63210004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 3 | `sa23_sr[5]$_DFF_P_/D` | -0.021211 | -0.063612 | 16 | 7 | 61833004.0 | slow_slew | OAI33_X1@_16121_/ZN (slew 61833004.0), XOR2_X2@_13050_/Z (slew 61395004.0) |
| 4 | `sa23_sr[7]$_DFF_P_/D` | -0.021168 | None | 16 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X2@_13121_/ZN (slew 38074004.0) |
| 5 | `sa20_sr[7]$_DFF_P_/D` | -0.020621 | None | 15 | 6 | 50210000.0 | slow_slew | AOI222_X1@_14167_/ZN (slew 50210000.0), XNOR2_X2@_14128_/ZN (slew 48551004.0) |
| 6 | `sa11_sr[3]$_DFF_P_/D` | -0.020303 | None | 13 | 5 | 54910000.0 | slow_slew | XOR2_X2@_16092_/Z (slew 54909000.0), AOI222_X2@_16838_/ZN (slew 46332004.0) |
| 7 | `sa23_sr[4]$_DFF_P_/D` | -0.019906 | -0.067301 | 14 | 7 | 61395004.0 | slow_slew | XOR2_X2@_13050_/Z (slew 61395004.0), NOR2_X1@_13133_/ZN (slew 46299000.0) |
| 8 | `sa31_sr[3]$_DFF_P_/D` | -0.018832 | -0.076926 | 15 | 5 | 44625000.0 | slow_slew | XNOR2_X2@_11966_/ZN (slew 44583000.0), AOI221_X2@_15639_/ZN (slew 37495000.0) |
| 9 | `sa22_sr[2]$_DFF_P_/D` | -0.01833 | -0.065803 | 16 | 22 | 38023000.0 | high_fanout slow_slew | AOI221_X1@_12649_/ZN (slew 38023000.0), NOR2_X1@_12222_/ZN (slew 34453000.0) |
| 10 | `sa21_sr[1]$_DFF_P_/D` | -0.017765 | None | 14 | 5 | 43095000.0 | slow_slew | AOI222_X2@_20702_/ZN (slew 43095000.0), AOI221_X2@_20713_/ZN (slew 42378004.0) |

Tag histogram: slow_slew=40, io_constrained=20, high_fanout=8

vs reference: improved 13, regressed 0, new in worst list 7, gone 7
- improved `sa11_sr[3]$_DFF_P_/D`: -0.0247 -> -0.0203
- improved `sa23_sr[0]$_DFF_P_/D`: -0.0242 -> -0.0218
- improved `sa23_sr[5]$_DFF_P_/D`: -0.0234 -> -0.0212
- improved `sa23_sr[7]$_DFF_P_/D`: -0.0233 -> -0.0212
- improved `sa01_sr[1]$_DFF_P_/D`: -0.0232 -> -0.0152

### nangate45/ibex

FAILED: timeout

### nangate45/jpeg

FAILED: timeout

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
```
