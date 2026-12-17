# B05_REBUFFER — Rebuffer (buffer-tree DP)

status: **active**  |  layout: `box`

**Goal.** Build buffer trees that maximise driver slack with least area.

**Objective.** setup score 0.7 dWNS/period + 0.3 dTNS/(period*endpoints) after the CTS-stage setup repair (its BUFFER move = Rebuffer::rebufferPin) - 0.02 x relative change of total area (score.judge)

**Entry point.** `Rebuffer::fullyRebuffer / rebufferNet (used by repair_design, timing-driven placement, BUFFER move)`

**Runs at (ORFS).** inside timing-driven placement; inside setup repair (buffer move)

**Input.** one net: driver, sinks and their required times, Steiner tree

**Output.** the best buffer tree for that net (positions, buffer cells, driver size)

**Library split (library-agnostic check).** train on nangate45, asap7; hidden validation on sky130hd (never seen in training, PASS/FAIL only).

**Owned files (only these can change).** `src/Rebuffer.*`, `src/BufferedNet.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.

**Harness (knob overrides).**

```json
{
 "planner_max_turns": 40,
 "checkpoint": "cts",
 "propagated_clock": true,
 "pre_repair_args": "",
 "repair_timing_args": "-setup -repair_tns 100 -verbose",
 "score_fn": "setup",
 "setup_w_area": 0.02,
 "val_tier": "BOXVAL",
 "smoke_tcl_tests": [
  "rebuffer1",
  "rebuffer1_hier",
  "rebuffer_size_driver",
  "repair_setup1",
  "repair_setup2",
  "repair_setup3",
  "buffer_ports1",
  "repair_design1",
  "repair_wire1"
 ]
}
```
