# B02_TARGETS — Target selection

status: **not_started**  |  layout: `box`

**Goal.** Choose WHAT to fix so the same moves buy more slack.

**Objective.** setup score (as B01), with B01 at 0

**Entry point.** `called inside setup repair: RepairTargetCollector (violating endpoints, paths, driver pins)`

**Runs at (ORFS).** inside every setup-repair call

**Input.** timing graph after STA

**Output.** an ordered list of endpoints / paths / driver pins for setup repair to work on

**Owned files (only these can change).** `src/RepairTargetCollector.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.
