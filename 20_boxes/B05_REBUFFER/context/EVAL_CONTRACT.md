# Evaluation contract — B05_REBUFFER

How every candidate is measured (original OpenROAD everywhere except `src/Rebuffer.*`, `src/BufferedNet.*`):

1. Load the **post-CTS, pre-repair** checkpoint (`cts.odb`), stressed SDC, platform RC; `set_propagated_clock
   [all_clocks]`; `estimate_parasitics -placement`.                                                        -> **pre**
2. `repair_timing -setup -repair_tns 100 -verbose`: stock setup repair whose BUFFER move is
   `BufferCandidate -> Rebuffer::rebufferPin` (YOUR algorithm builds those buffer trees);
   `detailed_placement`, `check_placement`, re-estimate.                                                   -> **post**

Your code is also used by timing-driven placement (`fullyRebuffer`) and by repair_design's buffered-net repair in
the full flow; those paths must keep working (smoke tests), but the score comes from setup repair.

**Training:** nangate45 + asap7. **Hidden validation:** sky130hd (PASS/FAIL only). **Final test:** held-out designs.

**Hard gates:** as every setup box (no failures, determinism, hold, DRV, legality, LEC, area <= +10%, per-design WNS
regression <= 0.5% of period) + rebuffer/buffer_ports/repair_design smoke tests.

**Score:** `0.7 * dWNS/period + 0.3 * dTNS/(period*endpoints) - 0.02 * (relative change of total area)` after step 2,
mean over training designs; must beat the box champion by >= 0.0003 (min_score_gain). Better trees = more slack per buffer.
