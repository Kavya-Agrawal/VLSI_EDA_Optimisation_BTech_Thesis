# B02_TARGETS — Target selection

status: **active**  |  layout: `box`

**Goal.** Choose WHAT to fix so the same moves buy more slack.

**Objective.** setup score 0.7 dWNS/period + 0.3 dTNS/(period*endpoints) after the CTS-stage setup repair (post-CTS checkpoint, propagated clocks), with B01 at 0 (score.judge)

**Entry point.** `called inside setup repair: RepairTargetCollector (violating endpoints, paths, driver pins)`

**Runs at (ORFS).** inside every setup-repair call

**Input.** timing graph after STA

**Output.** an ordered list of endpoints / paths / driver pins for setup repair to work on

**Library split (library-agnostic check).** train on nangate45, asap7; hidden validation on sky130hd (never seen in training, PASS/FAIL only).

**Owned files (only these can change).** `src/RepairTargetCollector.*`

**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), `knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), `baseline/`, `candidates/`, `results/`, `agent_data/`.

**Harness (knob overrides).**

```json
{
 "checkpoint": "cts",
 "propagated_clock": true,
 "pre_repair_args": "",
 "repair_timing_args": "-setup -repair_tns 100 -verbose",
 "score_fn": "setup",
 "val_tier": "BOXVAL"
}
```
