# Evaluation contract — B04_DRV

How every candidate is measured (original OpenROAD everywhere except `src/RepairDesign.*`, `src/PreChecks.*`):

1. Load the **global-placement checkpoint** (`gp.odb`: ORFS 3_3_place_gp, timing-driven global placement done,
   cells not yet legalized, before resize.tcl's `repair_design`), stressed SDC, platform RC;
   `estimate_parasitics -placement`.                                                                      -> **pre**
2. `repair_design -verbose` (YOUR algorithm); `detailed_placement`, `check_placement`, re-estimate.        -> **post**
3. `repair_timing -setup -repair_tns 100 -verbose` (stock setup repair, i.e. what your netlist is handed to);
   `detailed_placement`, re-estimate.                                                                      -> **final**

**Training:** nangate45 + asap7. **Hidden validation:** sky130hd (PASS/FAIL only). **Final test:** held-out designs.

**Hard gates:** max slew / cap / fanout violations after step 2 (and after step 3) not more than the reference;
legal placement; deterministic; logically equivalent (LEC); setup WNS after step 3 not worse than the reference by
more than 0.5% of the period on any design; hold not broken; total area growth <= 10%; build + rsz unit tests +
repair_design/slew/fanout/cap/wire smoke tests pass; RSZ_EVOLVE counters.

**Score:** mean over training designs of `0.7 * dWNS/period + 0.3 * dTNS/(period*endpoints)` after step 3
`- 0.02 * (relative change of the area repair_design added)`; must beat the box champion by >= 0.0003 (min_score_gain).
A DRV fix that is legal but makes the following timing repair harder loses; so does one that wastes buffers.
