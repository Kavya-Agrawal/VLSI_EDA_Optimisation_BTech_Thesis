# Global goal shared by every box

**The final product is one evolved Resizer**: every box switched to 1 at the same time, built into one OpenROAD,
must beat original OpenROAD on **post-route** (sign-off) timing, across **all three libraries** (nangate45, asap7,
sky130hd), including designs and a library no agent ever trained on, without breaking area, power, DRC or runtime.

What that means for your box:
1. **Win locally, honestly.** Improve your box's own objective on its own harness; every gate is a hard limit.
2. **Do not export cost.** Your output is the next algorithm's input (see RESIZER_MAP.md). A gain that only moves
   work or damage to another box (more setup damage for setup repair to undo, more area or congestion for routing,
   more hold work, slower runtime) is not a gain and will show up when the switches are combined.
3. **Stay composable.** Other boxes evolve in parallel against original code and are later combined with yours: keep
   your public interfaces and their meaning, and do not depend on another box's private behaviour.
4. **Stay general.** No design, instance or cell names, no constants fitted to one library: the composed Resizer is
   judged on held-out designs and libraries.
5. **Stay deterministic and bounded.** Same input, same output; deterministic work limits, never wall-clock time.

After the per-box loops, the switch combinations (all 0, single boxes, pairs, all 1) are built and compared up to
post-route; interactions between boxes are measured there.
