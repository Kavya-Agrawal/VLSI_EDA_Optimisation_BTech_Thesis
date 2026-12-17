# Directions — B05_REBUFFER

- **Slew-aware pruning**: keep DP options whose slack is slightly worse but slew much better (helps downstream).
- **Buffer library subsetting**: characterize delay-per-area and prune dominated buffer sizes per technology at
  run time (never hard-code cell names).
- **Sink criticality clustering**: build the tree topology around critical sinks first (timing-driven Steiner
  topology) instead of the geometric tree.
- **Area recovery**: stronger area recovery on trees whose slack exceeds what the endpoint needs.
