"""The seven Resizer algorithm boxes: source of truth for box.json / BOX.md / _shared/RESIZER_MAP.md.

Ownership is exclusive: every editable file of src/rsz/src belongs to at most one box (checked by
registry.check_ownership). Files no box owns are the frozen shared core. Patterns are fnmatch patterns relative to
src/ (note: `*` also matches `/`, so top-level patterns are written without a directory and sub-folders explicitly)."""
from __future__ import annotations

from typing import Any

# The HOLD box's evaluation harness (knob overrides). The CTS-stage call of ORFS is `repair_timing` = setup then
# hold on a post-CTS netlist with propagated clocks; we run the two halves separately so each is measurable.
HOLD_KNOBS: dict[str, Any] = {
    "planner_max_turns": 40,      # box planners read their own + shared material before planning
    "checkpoint": "cts",
    "propagated_clock": True,
    "pre_repair_args": "-setup -repair_tns 100 -verbose",
    "repair_timing_args": "-hold -verbose",
    "score_fn": "hold",
    "val_tier": "BOXVAL",          # hidden validation = the box's val_pdks designs (another library)
    "bazel_unit_tests": ["//src/rsz/test:cpp_tests", "//src/rsz/test:TestResizer", "//src/rsz/test:TestPreChecks",
                         "//src/rsz/test:TestInsertBuffer", "//src/rsz/test:TestNestedJournal",
                         "//src/rsz/test:TestRepairHold", "//src/rsz/test:TestRepairHoldRollback"],
    "smoke_tcl_tests": ["repair_hold1", "repair_hold2", "repair_hold3", "repair_hold4", "repair_hold5",
                        "repair_hold6", "repair_hold7", "repair_hold8", "repair_setup1", "repair_design1"],
}

# B02 target selection: the CTS-stage setup repair call on the same post-CTS checkpoints (real clock skew).
TARGETS_KNOBS: dict[str, Any] = {
    "planner_max_turns": 40,      # box planners read their own + shared material before planning
    "checkpoint": "cts",
    "propagated_clock": True,
    "pre_repair_args": "",
    "repair_timing_args": "-setup -repair_tns 100 -verbose",
    "score_fn": "setup",
    "val_tier": "BOXVAL",
}

# B04 repair_design: global-placement checkpoint -> repair_design (measured, "post") -> legalize -> stock setup
# repair ("final"): DRV must be fixed; the score is the timing the following repair can reach, minus buffer area.
DRV_KNOBS: dict[str, Any] = {
    "planner_max_turns": 40,      # box planners read their own + shared material before planning
    "checkpoint": "gp",
    "propagated_clock": False,
    "pre_repair_args": "",
    "repair_cmd": "repair_design",
    "repair_timing_args": "-verbose",
    "final_repair_args": "-setup -repair_tns 100 -verbose",
    "score_fn": "drv",
    "val_tier": "BOXVAL",
    "smoke_tcl_tests": ["repair_design1", "repair_design2", "repair_design3", "repair_design4", "repair_design5",
                        "repair_design6", "repair_slew1", "repair_slew2", "repair_slew3", "repair_fanout1",
                        "repair_fanout2", "repair_cap1", "repair_wire1", "repair_wire2", "repair_setup1"],
}

# B05 rebuffer: Rebuffer::rebufferPin is setup repair's BUFFER move, so B05 uses the CTS-stage setup repair harness
# (like B02) and also rewards buffer trees that buy the slack with less area.
REBUFFER_KNOBS: dict[str, Any] = {
    "planner_max_turns": 40,      # box planners read their own + shared material before planning
    "checkpoint": "cts",
    "propagated_clock": True,
    "pre_repair_args": "",
    "repair_timing_args": "-setup -repair_tns 100 -verbose",
    "score_fn": "setup",
    "setup_w_area": 0.02,
    "val_tier": "BOXVAL",
    "smoke_tcl_tests": ["rebuffer1", "rebuffer1_hier", "rebuffer_size_driver", "repair_setup1", "repair_setup2",
                        "repair_setup3", "buffer_ports1", "repair_design1", "repair_wire1"],
}

# Runtime gate shared by every box (CPU time of the harness runs, load-independent): at most +30% in total and at
# most +50% on any design with >= 20 s reference CPU time.
for _k in (HOLD_KNOBS, TARGETS_KNOBS, DRV_KNOBS, REBUFFER_KNOBS):
    _k.setdefault("max_cpu_ratio", 1.30)
    _k.setdefault("max_cpu_ratio_design", 1.50)

BOXES: list[dict[str, Any]] = [
    {
        "id": "B01_SETUP", "name": "Setup repair (policies + moves)", "cluster": "setup_strategy",
        "status": "legacy", "layout": "legacy",
        "champion_tree": "02_openroad_evolved/champion_0035b/rsz",
        "champion_label": "champion 35b (strategy racer + portfolio capped at 1024 timing queries)",
        "owned": ["Optimizer.*", "OptimizerTypes.*", "MoveCommitter.*", "MoveTracker.*", "OptimizationPolicyConfig.*",
                  "RepairSetup*", "policy/*", "move/*"],
        "owned_exclude": ["policy/GlobalSizingPolicy.*"],
        "entry": "repair_timing -setup  ->  Resizer::repairSetup  ->  Optimizer::repairSetup  ->  policy/*",
        "call_points": ["floorplan (restricted: unbuffer,sizeup,swap,vt_swap)", "CTS (then hold)",
                        "global route (then hold)", "post-GRT on asap7 (vt_swap reroute only)"],
        "inputs": "a placed (or clocked) netlist whose setup slack is negative",
        "outputs": "the same netlist with resized / buffered / cloned / swapped cells and less negative setup slack",
        "goal": "Make slow paths fast: maximise setup WNS (first) and TNS after repair.",
        "objective": "setup score = 0.7 dWNS/period + 0.3 dTNS/(period*endpoints) (score.judge)",
        "knobs": {},
    },
    {
        "id": "B02_TARGETS", "name": "Target selection", "cluster": "targets", "status": "active", "layout": "box",
        # library-agnostic check: train on two libraries, validate (hidden, PASS/FAIL) on a third one
        "train_pdks": ["nangate45", "asap7"], "val_pdks": ["sky130hd"],
        "owned": ["RepairTargetCollector.*"], "owned_exclude": [],
        "entry": "called inside setup repair: RepairTargetCollector (violating endpoints, paths, driver pins)",
        "call_points": ["inside every setup-repair call"],
        "inputs": "timing graph after STA",
        "outputs": "an ordered list of endpoints / paths / driver pins for setup repair to work on",
        "goal": "Choose WHAT to fix so the same moves buy more slack.",
        "objective": "setup score 0.7 dWNS/period + 0.3 dTNS/(period*endpoints) after the CTS-stage setup repair "
                     "(post-CTS checkpoint, propagated clocks), with B01 at 0 (score.judge)",
        "knobs": TARGETS_KNOBS,
    },
    {
        "id": "B03_HOLD", "name": "Hold repair", "cluster": "hold", "status": "parked", "layout": "box",
        "parked_reason": "2026-12-17 baseline: zero hold violations on all 10 loop designs at the typical corner "
                         "(hold slack after setup repair is +5..23% of the period); needs a fast-corner (FF) hold "
                         "harness before it can be evolved.",
        # library-agnostic check: train on two libraries, validate (hidden, PASS/FAIL) on a third one
        "train_pdks": ["nangate45", "asap7"], "val_pdks": ["sky130hd"],
        "owned": ["RepairHold.*"], "owned_exclude": [],
        "entry": "repair_timing -hold  ->  Resizer::repairHold  ->  RepairHold::repairHold",
        "call_points": ["CTS stage, right after setup repair in the same repair_timing call",
                        "global-route stage, right after setup repair"],
        "inputs": "post-CTS netlist (propagated clocks) on which setup repair has just run; endpoints whose data "
                  "arrives too early (negative hold slack)",
        "outputs": "the same netlist plus delay (hold) buffers / resized cells; hold slack >= 0",
        "goal": "Fix every hold violation while hurting setup timing and area as little as possible.",
        "objective": "gate: hold violations / residual hold TNS no worse than reference; score = 0.5 dWNS_setup/period "
                     "+ 0.3 dTNS_setup/(period*endpoints) - 0.02 x relative change of hold-buffer area (score.judge_hold)",
        "knobs": HOLD_KNOBS,
    },
    {
        "id": "B04_DRV", "name": "Repair design (DRV)", "cluster": "drv", "status": "active", "layout": "box",
        "train_pdks": ["nangate45", "asap7"], "val_pdks": ["sky130hd"],
        "owned": ["RepairDesign.*", "PreChecks.*"], "owned_exclude": [],
        "entry": "repair_design  ->  Resizer::repairDesign  ->  RepairDesign::repairDesign",
        "call_points": ["after global placement (resize step)", "after global route", "inside timing-driven placement (undone)"],
        "inputs": "placed netlist with max slew / cap / fanout / wire-length violations",
        "outputs": "electrically legal netlist (repeaters inserted, drivers resized)",
        "goal": "Make the design electrically legal with buffers that also help (or at least do not hurt) timing.",
        "objective": "gate: DRV after repair_design not more than the reference; score = 0.7 dWNS/period + 0.3 "
                     "dTNS/(period*endpoints) after the stock setup repair that follows - 0.5 x (change of the area "
                     "repair_design adds) / design area (score.judge_drv)",
        "knobs": DRV_KNOBS,
    },
    {
        "id": "B05_REBUFFER", "name": "Rebuffer (buffer-tree DP)", "cluster": "buffering", "status": "active",
        "layout": "box", "train_pdks": ["nangate45", "asap7"], "val_pdks": ["sky130hd"], "owned": ["Rebuffer.*", "BufferedNet.*"], "owned_exclude": [],
        "entry": "Rebuffer::fullyRebuffer / rebufferNet (used by repair_design, timing-driven placement, BUFFER move)",
        "call_points": ["inside timing-driven placement", "inside setup repair (buffer move)"],
        "inputs": "one net: driver, sinks and their required times, Steiner tree",
        "outputs": "the best buffer tree for that net (positions, buffer cells, driver size)",
        "goal": "Build buffer trees that maximise driver slack with least area.",
        "objective": "setup score 0.7 dWNS/period + 0.3 dTNS/(period*endpoints) after the CTS-stage setup repair "
                     "(its BUFFER move = Rebuffer::rebufferPin) - 0.02 x relative change of total area (score.judge)",
        "knobs": REBUFFER_KNOBS,
    },
    {
        "id": "B06_GLOBAL_SIZING", "name": "Global sizing (Lagrangian relaxation)", "cluster": "global_sizing",
        "status": "not_started", "layout": "box",
        "owned": ["policy/GlobalSizingPolicy.*", "LRSubproblem.*"], "owned_exclude": [],
        "entry": "repair_timing -phases GLOBAL_SIZING  ->  GlobalSizingPolicy",
        "call_points": ["optional phase of setup repair (off by default)"],
        "inputs": "whole netlist + timing graph",
        "outputs": "a new size for every gate, chosen jointly",
        "goal": "Size all gates at once instead of one by one.",
        "objective": "setup score with -phases including GLOBAL_SIZING",
        "knobs": {},
    },
    {
        "id": "B07_POWER", "name": "Power recovery", "cluster": "power", "status": "not_started", "layout": "box",
        "owned": ["RecoverPower.*"], "owned_exclude": [],
        "entry": "repair_timing -recover_power  ->  RecoverPower::recoverPower",
        "call_points": ["after global route (only when RECOVER_POWER > 0; off by default)"],
        "inputs": "timing-clean netlist with slack to spare",
        "outputs": "smaller / higher-Vt cells on non-critical paths",
        "goal": "Save power and area without creating timing violations.",
        "objective": "power/area reduction with setup and hold gates",
        "knobs": {},
    },
]

FROZEN_NOTE = ("Shared core (owned by no box, frozen for every box): Resizer.cc/.hh/.tcl/.i, DelayEstimator*, "
               "SequentialTimingEstimator, SkewBudget, PathGroupFilter, SwapPinsEquivalence, SwapArithModules, "
               "Graphics, MakeResizer, OdbCallBack, include/rsz/*, BUILD. A box can only change its own files and "
               "cannot add new source files (BUILD lists sources explicitly).")
