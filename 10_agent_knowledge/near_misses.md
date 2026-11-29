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
