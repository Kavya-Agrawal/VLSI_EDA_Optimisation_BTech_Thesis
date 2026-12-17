# B06_GLOBAL_SIZING — Global sizing (Lagrangian relaxation)

status: **not_started**  |  layout: `box`

**Goal.** Size all gates at once instead of one by one.

**Objective.** setup score with -phases including GLOBAL_SIZING

**Entry point.** `repair_timing -phases GLOBAL_SIZING  ->  GlobalSizingPolicy`

**Runs at (ORFS).** optional phase of setup repair (off by default)

**Input.** whole netlist + timing graph

**Output.** a new size for every gate, chosen jointly

**Owned files (only these can change).** `src/policy/GlobalSizingPolicy.*`, `src/LRSubproblem.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.
