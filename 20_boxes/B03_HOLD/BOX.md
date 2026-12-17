# B03_HOLD — Hold repair

status: **parked**  |  layout: `box`

**Parked.** 2026-12-17 baseline: zero hold violations on all 10 loop designs at the typical corner (hold slack after setup repair is +5..23% of the period); needs a fast-corner (FF) hold harness before it can be evolved.

**Goal.** Fix every hold violation while hurting setup timing and area as little as possible.

**Objective.** gate: hold violations / residual hold TNS no worse than reference; score = 0.5 dWNS_setup/period + 0.3 dTNS_setup/(period*endpoints) - 0.02 x relative change of hold-buffer area (score.judge_hold)

**Entry point.** `repair_timing -hold  ->  Resizer::repairHold  ->  RepairHold::repairHold`

**Runs at (ORFS).** CTS stage, right after setup repair in the same repair_timing call; global-route stage, right after setup repair

**Input.** post-CTS netlist (propagated clocks) on which setup repair has just run; endpoints whose data arrives too early (negative hold slack)

**Output.** the same netlist plus delay (hold) buffers / resized cells; hold slack >= 0

**Library split (library-agnostic check).** train on nangate45, asap7; hidden validation on sky130hd (never seen in training, PASS/FAIL only).

**Owned files (only these can change).** `src/RepairHold.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.

**Harness (knob overrides).**

```json
{
 "planner_max_turns": 40,
 "checkpoint": "cts",
 "propagated_clock": true,
 "pre_repair_args": "-setup -repair_tns 100 -verbose",
 "repair_timing_args": "-hold -verbose",
 "score_fn": "hold",
 "val_tier": "BOXVAL",
 "bazel_unit_tests": [
  "//src/rsz/test:cpp_tests",
  "//src/rsz/test:TestResizer",
  "//src/rsz/test:TestPreChecks",
  "//src/rsz/test:TestInsertBuffer",
  "//src/rsz/test:TestNestedJournal",
  "//src/rsz/test:TestRepairHold",
  "//src/rsz/test:TestRepairHoldRollback"
 ],
 "smoke_tcl_tests": [
  "repair_hold1",
  "repair_hold2",
  "repair_hold3",
  "repair_hold4",
  "repair_hold5",
  "repair_hold6",
  "repair_hold7",
  "repair_hold8",
  "repair_setup1",
  "repair_design1"
 ]
}
```
