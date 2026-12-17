# Boxes — public summaries

Status and goal of every box. Internal knowledge of a box is private to it.

- **B01_SETUP** (Setup repair (policies + moves)) — legacy. Goal: Make slow paths fast: maximise setup WNS (first) and TNS after repair. Current champion: champion 35b (strategy racer + portfolio capped at 1024 timing queries).
- **B02_TARGETS** (Target selection) — not_started. Goal: Choose WHAT to fix so the same moves buy more slack. Current champion: original OpenROAD.
- **B03_HOLD** (Hold repair) — active. Goal: Fix every hold violation while hurting setup timing and area as little as possible. Current champion: iteration 0.
- **B04_DRV** (Repair design (DRV)) — not_started. Goal: Make the design electrically legal with buffers that also help (or at least do not hurt) timing. Current champion: original OpenROAD.
- **B05_REBUFFER** (Rebuffer (buffer-tree DP)) — not_started. Goal: Build buffer trees that maximise driver slack with least area. Current champion: original OpenROAD.
- **B06_GLOBAL_SIZING** (Global sizing (Lagrangian relaxation)) — not_started. Goal: Size all gates at once instead of one by one. Current champion: original OpenROAD.
- **B07_POWER** (Power recovery) — not_started. Goal: Save power and area without creating timing violations. Current champion: original OpenROAD.
