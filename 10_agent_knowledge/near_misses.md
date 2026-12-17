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

## iteration 28 (setup_strategy): Perturbation-kick Iterated Local Search: replay archived near-miss moves as multi-move kicks on the worst-path cone, re-
- per design vs champion: gcd +0.0e-4, aes -36.8e-4, ibex +32.7e-4, jpeg -65.8e-4
- won on: ibex
- patch: `/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0028_setup_strategy/candidate.patch`

## iteration 30 (sizing): Functional output re-implementation: replace critical outputs of single-size compound cells (HA_X1/FA_X1) with measured,
- per design vs champion: gcd +0.0e-4, aes +0.0e-4, ibex +48.2e-4, jpeg +13.0e-4
- won on: ibex, jpeg
- patch: `/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0030_sizing/candidate.patch`

## iteration 31 (sizing): Critical-cone local resynthesis: k-cut Boolean matching of non-upsizable stages into resizable covers, DRV-first lexicog
- per design vs champion: gcd -13.0e-4, aes +119.7e-4, ibex -69.1e-4, jpeg +19.6e-4
- won on: aes, jpeg
- patch: `/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0031_sizing/candidate.patch`

## iteration 32 (setup_strategy): Measured operator racing: race re-implementation, k-cut resynthesis and their compositions from one post-PARALLEL_EVAL c
- per design vs champion: gcd +0.0e-4, aes +0.1e-4, ibex +50.6e-4
- won on: ibex
- patch: `/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0032_setup_strategy/candidate.patch`

## iteration 35 (setup_strategy): In-tool strategy racer: run complete alternative phase orders from one checkpoint, keep the lexicographically best (DRV,
- per design vs champion: gcd +0.0e-4, aes +0.0e-4, ibex +52.2e-4, gcd +33.0e-4, aes +0.0e-4, gcd +29.4e-4
- won on: ibex, gcd, gcd
- patch: `/Users/kavyaagrawal/Desktop/Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0035_setup_strategy/candidate.patch`
