# Rulebase — B05_REBUFFER (self-evolving)

## Safety [fixed]
- Edit only `src/Rebuffer.cc/.hh` and `src/BufferedNet.cc/.hh`. Other edits are reverted automatically.
- Buffer trees must preserve the net's function and respect max slew/cap/fanout; journal/rollback must still undo
  every inserted buffer.
- Deterministic (stable tie-breaks in the DP / beam, no wall clock); bounded effort (deterministic work limits).

## Method
- The lever: the buffering DP (candidate generation, pruning, cost model), buffer cell choice, driver sizing with the
  tree, area recovery, and when a rebuffer result is accepted.
