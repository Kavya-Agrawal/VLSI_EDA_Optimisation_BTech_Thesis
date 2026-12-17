# Structured evolution of OpenROAD: algorithm map, evolvable slots, ablation design

Pinned versions: OpenROAD `6932b62` (2026-11-09), ORFS `a47d4fd` (2026-11-11).
Everything below was read from those sources. Line counts are `wc -l` of `src/*.cc|cpp`.

---

## 1. The real ORFS flow: one linear pipeline with nested calls

ORFS is **not** a DAG with parallel branches. It is one sequence of stages that pass a
single `.odb` database along, and each stage calls several algorithms in order. The
"parallelism" exists only *inside* algorithms (multi-threaded STA, `PARALLEL_EVAL`, our
racer arms). The important structure is that some algorithms are **nested inside other
tools** and are **called repeatedly at different stages, with different restrictions**.

```
1 synth      yosys/abc ──► eliminate_dead_logic
2 floorplan  initialize_floorplan ─► repair_tie_fanout ─► repair_timing -setup
             [-skip_last_gasp -sequence "unbuffer,sizeup,swap,vt_swap"]   (no placement, no wires)
             ─► macro_place ─► tapcell ─► pdngen
3 place      gpl -skip_io ─► place_pins ─► remove_buffers ─► buffer_ports ─►
             gpl -timing_driven ──┐  (at each overflow checkpoint, nested:)
                                  └► rsz::findResizeSlacks: estimate_parasitics ─►
                                     repair_design ─► fullyRebuffer ─► [repair_setup*] ─►
                                     net slacks ─► journal RESTORE ─► gpl net weights
             ─► repair_design                                      (resize.tcl)
             ─► [repair_timing  only if ENABLE_PLACE_REPAIR_TIMING=1, default 0]
             ─► dpl (+ improve_placement, optimize_mirroring)
4 cts        repair_clock_inverters ─► TritonCTS (+repair_clock_nets, SkewBudget) ─► dpl
             ─► repair_timing  (setup AND hold) ─► dpl
5 grt        global_route ─► repair_design (GRT parasitics) ─► incr. grt+dpl ─►
             repair_timing (setup AND hold) ─► incr. grt+dpl ─►
             asap7:  repair_timing -setup -sequence "vt_swap reroute" -repair_tns 0  (no dpl after!)
             ng45/sky130: recover_power (no-op, RECOVER_POWER=0) ─► repair_antennas
6 route      detailed_route (drt) ─► antenna loop ─► filler ─► density fill ─► final STA
```
`*` `-timing_driven_repair_timing` is off by default.

**Facts that matter for the thesis:**

| Fact | Consequence |
|---|---|
| `ENABLE_PLACE_REPAIR_TIMING=0` for all 16 designs | Our evaluator's call point (`3_5_place_dp` + `repair_timing`, ideal clocks) **does not exist in the real flow**. It was a stand-in for the CTS-stage call. |
| A no-flag `repair_timing` runs setup **then hold** | At CTS/GRT the setup moves are immediately followed by hold buffering. That interaction was never scored. |
| The floorplan call restricts moves; the asap7 post-GRT call allows only `vt_swap reroute` | A champion must honour `-sequence`/`-skip_*`. Champion 35's racer/portfolio did not, which caused the asap7 GRT failures (DPL-0033). |
| `repair_design` + `fullyRebuffer` run *inside* timing-driven placement, then are undone | Those algorithms shape **placement** through net weights even though their edits are thrown away. |
| `nangate45/aes` sets `SKIP_INCREMENTAL_REPAIR=1` | No GRT-stage repair on that design. |

---

## 2. Resizer (rsz) algorithm inventory

| # | Algorithm (Tcl / C++) | LOC | Called at (default flow) | Evolved so far? | Evolvability |
|---|---|---|---|---|---|
| **A1** | `remove_buffers` (Resizer.cc) | small | place, once | no | low: simple, little upside |
| **A2** | `buffer_ports` | small | place, once | no | low |
| **A3** | `repair_tie_fanout` | small | floorplan | no | none |
| **A4** | `repair_design`: DRV repair (max slew/cap/fanout/wire); early sizing round, gain buffering, recursive wire/junction/load repeater insertion (`RepairDesign.cc`) | 2480 | resize, GRT, **inside gpl** | no | **high**: buffers placed here dominate wirelength and slew; a clean local metric (DRV count, buffer area, WNS after) |
| **A5** | `Rebuffer` / `fullyRebuffer`: van-Ginneken-style buffer-tree dynamic programming + area-recovery beam (`Rebuffer.cc`, `BufferedNet.cc`) | 3796 + 1183 | inside gpl; BUFFER move of setup repair | 1 small patch | **high**: a classic algorithm with known improvement directions (slew-aware pruning, buffer library subsets, beam width) |
| **A6** | `repair_timing -setup` (Optimizer + policies + 13 move generators) | ~15k | floorplan (restricted), CTS, GRT, post-GRT (restricted) | **yes: all 35 iterations** | already exploited; split into sub-slots below |
| A6a | target selection: which endpoints/paths/pins (`RepairTargetCollector.cc`) | 2956 | inside A6 | no | **high**: what to fix matters as much as how |
| A6b | move generators: sizeup, swap pins, buffer, clone, split load, unbuffer, VT swap, size-down-fanout, buffer→inverters, reroute (`move/`) | ~6k | inside A6 | sizeup, split load (often) | medium: mostly explored |
| A6c | phase schedule / acceptance (LEGACY, PARALLEL_EVAL, WNS, TNS, LAST_GASP, CRIT_VT_SWAP, REROUTE; `Optimizer.cc`, `MoveCommitter.cc`) | ~5k | inside A6; default `LEGACY LAST_GASP` + implicit `CRIT_VT_SWAP` | yes (racer, portfolio) | saturated; must respect caller restrictions |
| **A7** | `repair_timing -hold`: hold buffer insertion (`RepairHold.cc`) | 1016 | CTS, GRT | no | **high**: it runs right after setup repair and can undo setup gains; buffer choice and placement affect congestion |
| **A8** | `recover_power`: downsize / high-VT non-critical gates (`RecoverPower.cc`) | 516 | off by default | no | medium: a power/area objective, a good second QoR axis for a paper |
| **A9** | `repair_clock_nets`, `repair_clock_inverters`; `SkewBudget` (useful skew) used by CTS | ~500 | CTS | no | medium |
| **A10** | `GLOBAL_SIZING`: Lagrangian-relaxation global sizing (`GlobalSizingPolicy.cc`, `LRSubproblem.cc`) | 1814 | optional phase, not default | no | **high**: a global method, a natural place for multiplier-update heuristics |

**Gap:** 35 iterations explored one slot (A6) at one call point. A4, A5, A6a, A7 and A10
are untouched, and they are the algorithms that run at the stages that decide post-route
QoR.

---

## 3. Other OpenROAD tools coupled to the resizer

Criteria: (a) direct data or control coupling with rsz, (b) a small, self-contained
heuristic, (c) a cheap local metric, (d) affects post-route QoR.

| # | Tool / heuristic | Coupling with rsz | Size | Verdict |
|---|---|---|---|---|
| **G1** | **gpl timing-driven net weighting**: `computeTimingNetWeight` (linear criticality ramp, `timingBase.cpp:39`), worst-net percentage, re-weight overflow points | gpl calls `rsz::findResizeSlacks` (A4 + A5) and turns slacks into weights | tens of lines (whole gpl: 26k) | **Best second target.** A tiny function with a very large lever on placement, so on post-route timing; easy to evolve safely. |
| **E1** | **est: parasitic estimation** (Steiner tree → wire RC, `est/src`) | every rsz decision trusts it | 2973 | **Strong.** Its objective is *correlation with post-route extraction*; it attacks the pre/post-route gap directly. Fast to score (no flow rerun per sample). |
| **R1** | **rmp: timing-driven logic restructuring** (`restructure`, `resynth`, `resynth_annealing`, `resynth_genetic`; strategy classes annealing / genetic / slack-tuning / zero-slack) | uses Resizer for fanin/fanout cones and timing (12 files reference rsz) | 1996 | **Strong and novel.** Not used in default ORFS, so an evolved R1* is a *new* flow step before repair_timing; a clean strategy interface. |
| C1 | cts: TritonCTS clustering / buffering | calls rsz `repairClkNets`, `computeSkewBudget`, buffer-list inference | 10k | medium: affects hold/skew; heavier |
| D1 | dpl / dpo: legalization and `improve_placement` | runs after every rsz call | 21k | medium: displacement after resizing hurts timing; local metric = displacement and HPWL |
| GR1 | grt: congestion / layer assignment, incremental reroute | rsz REROUTE move, GRT parasitics | 33k | low for now: big, slow to evaluate |
| drt, mpl, ppl, pdn | | none | | out of scope |

**Recommendation:** rsz (A4, A5, A6a, A7, A10) + **G1** + **E1**, with **R1** as the
"new step" experiment. G1 and E1 are the links that let the resizer see post-route
reality; R1 gives logic-level moves that the resizer cannot make.

---

## 4. The structured framework

### 4.1 Slots
Each algorithm Ai becomes a **slot** with:
- **code scope**: the files the coder may edit (an extension of `09_agent_context/clusters.json`),
- **contract**: invariants every Ai* must keep (honour `-sequence`/`-skip_*`; leave placement
  legal or call dpl; deterministic; bounded work counter; no new dont_use cells; LEC-equivalent),
- **local harness**: a checkpoint of the stage where Ai really runs, plus a fast local metric,
- **flow harness**: full ORFS to `6_final` (post-route), run only for finalists.

| Slot | Checkpoint (real call point) | Local metric (minutes) |
|---|---|---|
| A4 repair_design | `3_3_place_gp` → resize; also the GRT copy | DRV count, buffer area, WNS/TNS after `repair_design` |
| A5 rebuffer | the nets that gpl's `findResizeSlacks` repairs | slack at driver, buffer area, run time |
| A6a target selection | `4_1_cts` pre-repair (propagated clocks) | setup WNS/TNS after CTS-stage repair |
| A7 hold | `4_1_cts` after setup repair | hold TNS, setup degradation, buffer count |
| A10 global sizing | `4_1_cts` pre-repair | WNS/TNS/area |
| G1 net weights | `3_2_place_iop` → gpl → dpl | WNS/TNS at `3_5` with fixed downstream (stock) repair, HPWL |
| E1 parasitics | any routed `6_final` | rank correlation of estimated vs extracted net delay / slack |
| R1 restructure | `3_5_place_dp` → restructure → stock CTS repair | WNS/TNS/area at CTS |

The existing agent loop (planner → cluster-scoped coder → evaluator) is reused as-is; only
the slot definition (scope + contract + harness) changes. Each slot evolves **against the
stock versions of every other slot**, so Ai* is an isolated improvement.

### 4.2 Combination / ablation study
With k evolved slots, each slot is a factor at two levels (stock Ai, evolved Ai*).
- **k ≤ 5:** full factorial, 2^k flow configurations (32 for k = 5) × designs × constraint sets.
- **k > 5:** a fractional factorial of resolution IV (2^(k-p) runs). Main effects stay
  unconfounded with 2-way interactions.
- **Outputs:** main effect of each Ai*, 2-way interactions (e.g. A6a* × A7*: setup gains
  undone by hold), and the best combination. Contribution is reported per slot as a **Shapley
  value** over the factorial results (exact for k ≤ 5).
- **Statistics:** a paired comparison per design (same seeds); Wilcoxon signed-rank across
  designs; geometric-mean ratios for WNS/TNS/area/power/runtime.
- **Objective in the paper:** post-route (`6_final`) WNS/TNS, with area, power, DRC and
  runtime as constraints. The local metrics are only for search.

### 4.3 Compute on avslab (16 threads, 70 GB)
- Factorial: one full flow ≈ 10–90 min stock. 32 configurations × 16 designs × 1 constraint set
  ≈ 512 flows ≈ 1.5–2 days at 14 parallel jobs.
- **Fractional** (16 runs) or a **9-design** subset halves that.
- Duplicate-period designs (7 of 16) need one constraint set only.

---

## 5. Lessons from the champion-35 post-route campaign that this design fixes

1. **Score at the real call point.** The post-place call we trained on is off in ORFS.
2. **Respect the caller's restrictions.** The restricted floorplan / post-GRT calls broke
   champion 35 (asap7 GRT failures).
3. **Bounded and deterministic.** A work counter, not wall-clock. An unbounded portfolio ran
   for hours at floorplan.
4. **Full-flow gate before acceptance into the factorial.** Every Ai* must finish all 16
   designs through `6_final` without new failures.

---

## 6. Proposed order

1. Build the slot harnesses: checkpoints at `3_2`, `3_3`, `4_1` pre-repair and `6_final`
   from the stock flow, for 16 designs. One stock campaign, already partly available from
   the post-route run.
2. Baseline sensitivity: enable/disable or parameter-sweep each stock slot (e.g.
   `GPL_TIMING_DRIVEN=0`, `-skip_*`, `GLOBAL_SIZING` phase on/off, `restructure` on/off) to
   see which slots move post-route QoR at all. This is cheap and needs no LLM. It tells us
   where to spend agent iterations.
3. Evolve the 3–5 slots with the biggest headroom (expected: G1, A6a at CTS, A7, A4).
4. Factorial study and paper tables.
