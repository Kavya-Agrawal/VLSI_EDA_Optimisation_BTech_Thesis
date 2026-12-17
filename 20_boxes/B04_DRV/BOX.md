# B04_DRV — Repair design (DRV)

status: **active**  |  layout: `box`

**Goal.** Make the design electrically legal with buffers that also help (or at least do not hurt) timing.

**Objective.** gate: DRV after repair_design not more than the reference; score = 0.7 dWNS/period + 0.3 dTNS/(period*endpoints) after the stock setup repair that follows - 0.02 x relative change of the area repair_design adds (score.judge_drv)

**Entry point.** `repair_design  ->  Resizer::repairDesign  ->  RepairDesign::repairDesign`

**Runs at (ORFS).** after global placement (resize step); after global route; inside timing-driven placement (undone)

**Input.** placed netlist with max slew / cap / fanout / wire-length violations

**Output.** electrically legal netlist (repeaters inserted, drivers resized)

**Library split (library-agnostic check).** train on nangate45, asap7; hidden validation on sky130hd (never seen in training, PASS/FAIL only).

**Owned files (only these can change).** `src/RepairDesign.*`, `src/PreChecks.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.

**Harness (knob overrides).**

```json
{
 "planner_max_turns": 40,
 "checkpoint": "gp",
 "propagated_clock": false,
 "pre_repair_args": "",
 "repair_cmd": "repair_design",
 "repair_timing_args": "-verbose",
 "final_repair_args": "-setup -repair_tns 100 -verbose",
 "score_fn": "drv",
 "val_tier": "BOXVAL",
 "smoke_tcl_tests": [
  "repair_design1",
  "repair_design2",
  "repair_design3",
  "repair_design4",
  "repair_design5",
  "repair_design6",
  "repair_slew1",
  "repair_slew2",
  "repair_slew3",
  "repair_fanout1",
  "repair_fanout2",
  "repair_cap1",
  "repair_wire1",
  "repair_wire2",
  "repair_setup1"
 ]
}
```
