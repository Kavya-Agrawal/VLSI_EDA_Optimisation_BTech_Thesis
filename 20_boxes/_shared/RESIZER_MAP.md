# The Resizer (OpenROAD `src/rsz`) — the outside view shared by every box

Read-only orientation for all boxes. Each box evolves ONE algorithm; every other box runs original OpenROAD code
unless its switch is 1. Nothing here is another box's private knowledge.

## Where the Resizer runs in the ORFS flow (one linear pipeline; nothing runs in parallel)

```
SYNTH        eliminate_dead_logic
FLOORPLAN    repair_tie_fanout -> repair_timing -setup  (restricted: unbuffer,sizeup,swap,vt_swap; no placement yet)
PLACEMENT    remove_buffers -> buffer_ports -> timing-driven global placement
               (inside it, repeatedly: repair_design -> rebuffer -> read slacks -> UNDO; slacks become net weights)
             -> repair_design            [B04_DRV, uses B05_REBUFFER]
CTS          repair_clock_inverters -> clock_tree_synthesis (+repair_clock_nets) -> detailed_placement
             -> repair_timing = setup repair [B01_SETUP, uses B02_TARGETS + B05_REBUFFER]
                                then hold repair [B03_HOLD]           -> detailed_placement
GLOBAL ROUTE global_route -> repair_design [B04] -> incremental route
             -> repair_timing = setup [B01] then hold [B03] -> incremental route
             -> asap7 only: repair_timing -setup -sequence "vt_swap reroute"   (others: recover_power [B07], off by default)
DETAILED ROUTE / FINAL (the Resizer is not called again)
```

Order matters: repair_design (electrically legal) -> setup repair (fast enough) -> hold repair (not too fast).
Each algorithm's output is the next one's input. Every Resizer algorithm trusts `estimate_parasitics`
(wire RC from placement, later from global routes) and OpenSTA timing.

## The boxes

| Box | Algorithm | Owns (src/rsz/src/) | Runs at | Input -> Output |
|---|---|---|---|---|
| `B01_SETUP` | Setup repair (policies + moves) | Optimizer.*, OptimizerTypes.*, MoveCommitter.*, MoveTracker.*, OptimizationPolicyConfig.*, RepairSetup*, policy/*, move/* (except policy/GlobalSizingPolicy.*) | floorplan (restricted: unbuffer,sizeup,swap,vt_swap); CTS (then hold); global route (then hold); post-GRT on asap7 (vt_swap reroute only) | a placed (or clocked) netlist whose setup slack is negative -> the same netlist with resized / buffered / cloned / swapped cells and less negative setup slack |
| `B02_TARGETS` | Target selection | RepairTargetCollector.* | inside every setup-repair call | timing graph after STA -> an ordered list of endpoints / paths / driver pins for setup repair to work on |
| `B03_HOLD` | Hold repair | RepairHold.* | CTS stage, right after setup repair in the same repair_timing call; global-route stage, right after setup repair | post-CTS netlist (propagated clocks) on which setup repair has just run; endpoints whose data arrives too early (negative hold slack) -> the same netlist plus delay (hold) buffers / resized cells; hold slack >= 0 |
| `B04_DRV` | Repair design (DRV) | RepairDesign.*, PreChecks.* | after global placement (resize step); after global route; inside timing-driven placement (undone) | placed netlist with max slew / cap / fanout / wire-length violations -> electrically legal netlist (repeaters inserted, drivers resized) |
| `B05_REBUFFER` | Rebuffer (buffer-tree DP) | Rebuffer.*, BufferedNet.* | inside timing-driven placement; inside setup repair (buffer move) | one net: driver, sinks and their required times, Steiner tree -> the best buffer tree for that net (positions, buffer cells, driver size) |
| `B06_GLOBAL_SIZING` | Global sizing (Lagrangian relaxation) | policy/GlobalSizingPolicy.*, LRSubproblem.* | optional phase of setup repair (off by default) | whole netlist + timing graph -> a new size for every gate, chosen jointly |
| `B07_POWER` | Power recovery | RecoverPower.* | after global route (only when RECOVER_POWER > 0; off by default) | timing-clean netlist with slack to spare -> smaller / higher-Vt cells on non-critical paths |

Shared core (owned by no box, frozen for every box): Resizer.cc/.hh/.tcl/.i, DelayEstimator*, SequentialTimingEstimator, SkewBudget, PathGroupFilter, SwapPinsEquivalence, SwapArithModules, Graphics, MakeResizer, OdbCallBack, include/rsz/*, BUILD. A box can only change its own files and cannot add new source files (BUILD lists sources explicitly).

## Switches
`20_boxes/SWITCHES.json` holds named switch vectors. Switch 1 = the box's current champion code, 0 = original
OpenROAD. A vector is composed into one rsz tree (`rszevolve box compose`) and built into one binary. While a box
evolves, every other box is at 0.
