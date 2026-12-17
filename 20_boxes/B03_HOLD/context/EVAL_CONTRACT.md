# Evaluation contract — B03_HOLD

How every HOLD candidate is measured (stock OpenROAD for everything except `src/RepairHold.*`):

1. Load the **post-CTS, pre-repair** checkpoint (`cts.odb`: ORFS 4_1_cts with SKIP_CTS_REPAIR_TIMING=1), the
   stressed SDC, the platform RC; `set_propagated_clock [all_clocks]`; `estimate_parasitics -placement`.  -> **pre**
2. `repair_timing -setup -repair_tns 100 -verbose` (original setup repair; this box does not own it).    -> **mid**
3. `repair_timing -hold -verbose` (YOUR algorithm).                                                         -> **post**
4. `detailed_placement`, `check_placement`, `estimate_parasitics -placement`, reports; LEC pre vs post netlist.

This mirrors the CTS-stage call of ORFS (`repair_timing` = setup then hold), split so each half is measurable.

**Hard gates (any one rejects):** hold-violating endpoints after step 3 not more than the reference; residual hold
TNS not worse than the reference (1 ps tolerance); setup WNS after step 3 not worse than the reference by more than
0.5% of the period on any design; no new DRV; legal placement; deterministic across replicates; logically
equivalent; area growth <= 10%; build + rsz unit tests + hold/setup smoke tests pass; RSZ_EVOLVE counters printed.

**Score (higher is better, mean over training designs, must beat the box champion by >= 0.002):**
`0.5 * dWNS_setup/period + 0.3 * dTNS_setup/(period*endpoints) - 0.02 * (relative change of hold-buffer area)`,
measured after step 3 vs the reference; hold-buffer area = area(post) - area(mid). A design may not regress by more
than 0.0005. Candidates must also not be worse than the champion on hidden validation designs (PASS/FAIL only).
