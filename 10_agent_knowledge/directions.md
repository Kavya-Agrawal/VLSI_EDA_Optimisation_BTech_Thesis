# Directions (operator, from iteration 35): close the generalisation gap

## The problem
Champion 33 gains WNS +6..11% / TNS +24..35% on its training designs but only WNS +2% / TNS +4% on unseen designs
and technologies (vs. the best stock setting per design). The goal now is TEST AS GOOD AS TRAIN: mechanisms that
help on every design and library, not ones tuned to Nangate45.

## What changed in the loop
- Training now spans 3 technologies: nangate45 gcd/aes/ibex/jpeg, asap7 gcd/aes, sky130hd gcd. ASAP7 times are in ps.
- A hidden validation set (3 more designs, 3 technologies) gates acceptance. You only see PASS/FAIL.
  A FAIL means the gain did not transfer: make the mechanism scale-free, not narrower.

## Rules for generalisation
- No magic constants tuned to one library or design. Derive every threshold from measured quantities at run time:
  clock period, slack distribution percentiles, the library's own drive-resistance / input-cap / delay ranges,
  fanout distribution, number of violating endpoints, stock move counts.
- Prefer mechanisms that are safe by construction on any design (measure-and-keep-best, monotone acceptance).
- Effort budgets must scale with design size (e.g. proportional to violating endpoints), never fixed counts.

## Out-of-the-box directions to try (highest priority first)
1. **In-tool strategy racer (a built-in oracle).** Stock has several complete repair strategies (LEGACY,
   PARALLEL_EVAL, LEGACY then PARALLEL_EVAL) and the champion adds its post phases. No single strategy wins on every
   design: on the study, PARALLEL_EVAL was best on ibex/jpeg, LEGACY on gcd/aes. Inside repair_timing, from one
   checkpoint, run several complete strategies (journal/undo or ECO journal between them), measure WNS then TNS,
   and keep the best one for THIS design; then run the champion's post phases on the winner. By construction this is
   never worse than the best stock strategy on any design: it builds the "best stock oracle" into the tool.
   Budget: total effort may grow several-fold (runtime is not scored) but must stay within the evaluation timeout.
2. **Library self-calibration.** At the start of repair, characterise the loaded library (delay vs load per cell
   family, buffer strength ladder, which cells are not up-sizable) and set every threshold of the champion phases
   from those measurements instead of fixed numbers. Aim: identical behaviour relative to each library.
3. **Two-sided robustness.** Before committing a phase result, also require that the slack histogram (not only WNS
   and TNS) does not get worse in its worst decile; this tends to transfer better across designs.
