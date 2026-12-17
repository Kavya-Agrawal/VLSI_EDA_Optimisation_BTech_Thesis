# Evaluation contract — B02_TARGETS

How every candidate is measured (original OpenROAD everywhere except `src/RepairTargetCollector.*`):

1. Load the **post-CTS, pre-repair** checkpoint (`cts.odb`: ORFS 4_1_cts with SKIP_CTS_REPAIR_TIMING=1), the
   stressed SDC and platform RC; `set_propagated_clock [all_clocks]`; `estimate_parasitics -placement`.   -> **pre**
2. `repair_timing -setup -repair_tns 100 -verbose` (stock setup repair driven by YOUR target selection);
   `detailed_placement`, `check_placement`, `estimate_parasitics -placement`.                              -> **post**
   This is the real CTS-stage setup repair call of ORFS (with real clock skew), not the ideal-clock post-placement
   proxy used by the old setup loop.

**Training:** nangate45 + asap7 designs. **Hidden validation:** sky130hd designs (a library never seen in training;
you only learn PASS/FAIL). **Final test:** held-out designs of all three libraries, never used in the loop.

**Hard gates:** no design fails; deterministic across replicates; hold WNS not worse than reference beyond 5 ps (or
below 0); no new DRV; legal placement; area growth <= 10%; no design's setup WNS worse than the reference by more than
0.5% of its period; logically equivalent (formal LEC); build + rsz unit tests + smoke tests pass; RSZ_EVOLVE counters.

**Score:** mean over training designs of `0.7 * dWNS/period + 0.3 * dTNS/(period * endpoints)` after step 2 vs the
box champion; must beat it by >= 0.002, and no design may regress by more than 0.0005.
