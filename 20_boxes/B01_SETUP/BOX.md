# B01_SETUP — Setup repair (policies + moves)

status: **legacy**  |  layout: `legacy`

**Goal.** Make slow paths fast: maximise setup WNS (first) and TNS after repair.

**Objective.** setup score = 0.7 dWNS/period + 0.3 dTNS/(period*endpoints) (score.judge)

**Entry point.** `repair_timing -setup  ->  Resizer::repairSetup  ->  Optimizer::repairSetup  ->  policy/*`

**Runs at (ORFS).** floorplan (restricted: unbuffer,sizeup,swap,vt_swap); CTS (then hold); global route (then hold); post-GRT on asap7 (vt_swap reroute only)

**Input.** a placed (or clocked) netlist whose setup slack is negative

**Output.** the same netlist with resized / buffered / cloned / swapped cells and less negative setup slack

**Owned files (only these can change).** `src/Optimizer.*`, `src/OptimizerTypes.*`, `src/MoveCommitter.*`, `src/MoveTracker.*`, `src/OptimizationPolicyConfig.*`, `src/RepairSetup*`, `src/policy/*`, `src/move/*` except `src/policy/GlobalSizingPolicy.*`

**Where its material lives (registered in place, nothing moved).** context `09_agent_context/`, knowledge `10_agent_knowledge/`, champion `02_openroad_evolved/champion/`, candidates `02_openroad_evolved/candidates/`, results `06_evolved_results/`, agent data `11_agent_data/`, baseline `05_baseline_results/`.

**Evolved version used when its switch is 1.** `02_openroad_evolved/champion_0035b/rsz` (champion 35b (strategy racer + portfolio capped at 1024 timing queries)).
