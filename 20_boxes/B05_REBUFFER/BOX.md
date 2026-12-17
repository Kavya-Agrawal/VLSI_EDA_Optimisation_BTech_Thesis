# B05_REBUFFER — Rebuffer (buffer-tree DP)

status: **not_started**  |  layout: `box`

**Goal.** Build buffer trees that maximise driver slack with least area.

**Objective.** setup score of the composed flow with only B05 at 1

**Entry point.** `Rebuffer::fullyRebuffer / rebufferNet (used by repair_design, timing-driven placement, BUFFER move)`

**Runs at (ORFS).** inside timing-driven placement; inside setup repair (buffer move)

**Input.** one net: driver, sinks and their required times, Steiner tree

**Output.** the best buffer tree for that net (positions, buffer cells, driver size)

**Owned files (only these can change).** `src/Rebuffer.*`, `src/BufferedNet.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.
