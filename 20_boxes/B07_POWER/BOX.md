# B07_POWER — Power recovery

status: **not_started**  |  layout: `box`

**Goal.** Save power and area without creating timing violations.

**Objective.** power/area reduction with setup and hold gates

**Entry point.** `repair_timing -recover_power  ->  RecoverPower::recoverPower`

**Runs at (ORFS).** after global route (only when RECOVER_POWER > 0; off by default)

**Input.** timing-clean netlist with slack to spare

**Output.** smaller / higher-Vt cells on non-critical paths

**Owned files (only these can change).** `src/RecoverPower.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.
