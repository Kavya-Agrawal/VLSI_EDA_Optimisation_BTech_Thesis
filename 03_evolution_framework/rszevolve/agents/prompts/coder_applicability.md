Your candidate built and ran, but the new mechanism never changed the netlist on any benchmark design:

{{COUNTERS}}

The hypothesis (HYPOTHESIS.md) cannot be judged until the mechanism actually acts. Relax the gating so it applies on
a meaningful share of the targets it was designed for (aes and ibex make hundreds to thousands of repair moves),
while keeping every safety invariant (journaling/rollback, legality, determinism, no new DRVs). Typical causes:
conditions that are never simultaneously true, thresholds outside the observed value range, the new code path being
reached only after the stock path already fixed the target, or a feature that is never enabled by default. Keep the
RSZ_EVOLVE counters, including an `_applied` counter. Update HYPOTHESIS.md with what you changed and end with the
same JSON block {"files_changed": [...], "summary": "...", "new_flags": [], "determinism_notes": "..."}.
