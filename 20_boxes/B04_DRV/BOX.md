# B04_DRV — Repair design (DRV)

status: **not_started**  |  layout: `box`

**Goal.** Make the design electrically legal with buffers that also help (or at least do not hurt) timing.

**Objective.** DRV must reach 0; score on timing after repair_design + downstream repair, buffer area

**Entry point.** `repair_design  ->  Resizer::repairDesign  ->  RepairDesign::repairDesign`

**Runs at (ORFS).** after global placement (resize step); after global route; inside timing-driven placement (undone)

**Input.** placed netlist with max slew / cap / fanout / wire-length violations

**Output.** electrically legal netlist (repeaters inserted, drivers resized)

**Owned files (only these can change).** `src/RepairDesign.*`, `src/PreChecks.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.
