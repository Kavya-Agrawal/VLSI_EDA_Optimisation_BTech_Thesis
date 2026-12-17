# Rulebase (self-evolving)

The planner may add, relax or tighten rules here after each iteration. Keep rules short and testable.
Rules marked [fixed] are safety constraints and cannot be removed by agents.

## Safety [fixed]
- Only files under the candidate `rsz/` tree may be edited. Never touch OpenSTA, odb, dbSta or other modules.
- The resizer must keep the design logically equivalent: no change to the netlist function, only sizing,
  buffering (insert/remove), cloning, pin swapping on commutative pins and VT swaps.
- Any move must keep the placement legalizable (`detailed_placement` must succeed) and must not create DRV
  violations beyond the reference.
- No non-determinism: no unordered iteration over pointer-keyed containers that changes results, no
  wall-clock-dependent decisions, no threads whose scheduling changes the outcome.
- Do not spend the iteration on runtime micro-optimisation or data-structure refactoring; the objective is
  WNS/TNS after `repair_timing`, judged by the evaluator.

## Method
- One hypothesis per iteration, written down before coding: problem -> current heuristic -> new approach ->
  why WNS/TNS should improve -> risks -> how we will see it in the path report.
- Prefer changes to *what* the algorithm decides (ordering, selection, acceptance, search strategy, cost
  model) over changes to *how fast* it does it.
- Read the evaluator's worst-path attribution before choosing a cluster; attack the dominant cause.

## proposed by planner, iteration 4

Treat gate-failed candidates as timing-unverified, preserve helper API compatibility, and require smoke logs to demonstrate successful initialization and repair execution before timing interpretation.

## proposed by planner, iteration 5

For feasibility-fallback hypotheses, measure rejected winners and profitable feasible alternatives; zero benchmark opportunities falsifies applicability without justifying relaxed safety checks.

## proposed by planner, iteration 6

Before using path maximum-fanout or worst-slew tags to justify data-net repair, locate the attributed driver relative to launch CK/Q and capture D.

## proposed by planner, iteration 7

For partition-search experiments, report opportunities reached, partitions selected, and finally retained topology; distinguish immediate-load slack proxies from endpoint TNS.

## proposed by planner, iteration 8

For measured move comparisons, verify identical restored checkpoints and regenerated STA targets; report trial, endpoint-retained, and final post-legalization gains separately.

## proposed by planner, iteration 9

Every candidate must print RSZ_EVOLVE counters showing how often the new decision differed from stock; candidates adding per-move trials must report per-phase runtime and finish JPEG within the timeout.

## proposed by planner, iteration 10

Sizing-selection changes must reduce to the stock ranking when no neighbouring arc violates, so unit-test master contracts stay intact, and must print the fraction of selections that differ from stock.

## proposed by planner, iteration 11

Multi-objective selection changes must use a WNS tolerance band whose width is printed, and must reduce exactly to stock when at most one objective term is active.

## proposed by planner, iteration 12

Acceptance-rule changes must print evaluated/flipped_to_accept/flipped_to_reject counts and the summed predicted dTNS of flipped moves, and must leave target ranking and generators stock so the effect can be attributed.

## proposed by planner, iteration 13

Once in-loop changes have perturbed stock trajectories in two or more iterations, prefer post-stock phases with an absolute (non-rolling) WNS floor anchored to the stock final state, and print the floor value and per-phase kept/rejected counts.

## proposed by planner, iteration 14

New move generators should first be introduced only inside the post-stock recovery phase, with stock-phase move counts printed to prove the stock trajectory is byte-identical.

## proposed by planner, iteration 15

Topology-changing moves (split/clone/buffer) must be accepted only on measured STA under a dual WNS floor max(stock-final, last-commit) and must print predicted vs measured dTNS per committed move.

## proposed by planner, iteration 16

Post-stock recovery phases must use a ratcheting WNS floor (never below the best committed recovery WNS) and print lr/bottleneck counters showing how often target ranking differs from the champion's static ranking.

## proposed by planner, iteration 17

Structural tree rebuilds must print per-net fanout before/after and predicted vs measured dTNS, and must guard every endpoint whose pre-move slack is above -1 ps against falling below -1 ps, not only global WNS.

## proposed by planner, iteration 18

A structural-move hypothesis is untested unless RSZ_EVOLVE counters show at least one committed application on the named target net; zero-application runs must be logged as infrastructure, not as evidence against the idea.

## proposed by planner, iteration 19

Recovery-phase target ranking must exclude clock-network pins (vertices before launch CK->Q) and print clock_stages_excluded; any comparison of alternatives must restore one identical checkpoint and print evaluated/committed counts per alternative type.

## proposed by planner, iteration 20

Post-stock phases added after champion recovery must call the champion recovery unchanged first and print its kept counts, so any later phase is measured against an identical champion state.

## proposed by planner, iteration 21

Sizing-cost changes must use the propagated input slew rather than default slew, and must print per-batch predicted vs measured dTNS and how many committed moves resize cells that drive non-upsizable masters.

## proposed by planner, iteration 22

Batched measured phases must report moves committed from rejected batches and moves dropped from accepted batches, and must guard every critical-set endpoint (within 3 ps of WNS) individually, not only global WNS.

## proposed by planner, iteration 23

Load-isolation moves must print per-committed-net driver master, fanout before/after and driver output slew before/after, and must target only drivers on data paths with no faster equivalent master or a rejected sizing attempt.

## proposed by planner, iteration 24

Every measured post-recovery phase, including any trailing run_greedy re-run, must guard all endpoints with pre-move slack below +50 ps (positive outputs included) against new violations, and must print guard rejections by rule.

## Safety [fixed] — hierarchical netlists (added after champion 23 crashed on held-out ASAP7 ibex)
- Designs may keep module hierarchy (OPENROAD_HIERARCHICAL). Iterating a net's connected pins can return
  hierarchical module pins whose instance is not a leaf cell. Before calling isLogicStdCell / staToDb / getMaster
  or replacing a cell, check `network_->isLeaf(inst)` (and that libertyCell(inst) != nullptr).
- The gates now run hierarchical rsz regression tests (repair_setup4_hier, repair_setup9_hier, split_load_hier,
  repair_setup_split_load_hier_only); a crash there rejects the candidate.

## proposed by planner, iteration 25

Load-isolation moves must print, per committed net, the chosen group count k, whether the driver is sequential, and per-group min endpoint slack before and after; register Q drivers are eligible only for data-side nets.

## proposed by planner, iteration 26

Pin-assignment moves must print, per changed cell, the master, the old and new permutation and the slack on every output cone before and after, plus cells_changed_vs_stock_choice; a run with zero changes counts as infrastructure, not evidence.

## Evaluation mode (from batch 4, iteration 30)
- Baseline and candidates are evaluated with stock's strongest pipeline:
  `repair_timing -setup -repair_tns 100 -phases "LEGACY PARALLEL_EVAL" -effort high`.
  The LEGACY phase runs first (this is where champions 13/20/23 live), then the PARALLEL_EVAL policy
  (policy/SetupParallelEvalPolicy*) continues from that state. Improvements must beat stock's best pipeline.
- Measured before the switch (stressed SDC): champion 23 + PARALLEL_EVAL beat the per-design best stock config on
  gcd (WNS +11%), aes (+32%), ibex (+2%, TNS +30%); jpeg slightly worse (-2.6% WNS). PARALLEL_EVAL alone is much
  better than LEGACY alone on ibex and jpeg, worse on gcd and aes: the two policies are complementary.
- PARALLEL_EVAL files are part of the setup_strategy cluster and can be evolved too.

## proposed by planner, iteration 27

Any ILS move followed by a greedy recovery re-run must checkpoint before the move and roll back the move and the re-run together if the combined (WNS, TNS) is lexicographically worse; print decomp_round_rollbacks.

## proposed by planner, iteration 28

Perturbation (non-monotonic) phases must wrap the whole phase in one outer checkpoint, verify final full-STA WNS and TNS against the pre-phase state before returning, and print archive_size, kicks_tried, kicks_accepted and final_restore.

## Method rule (added after iterations 24-28)
- Prefer adding new mechanisms as a final monotone polish pass after the existing recovery rounds, not interleaved
  inside them; interleaving changed later greedy trajectories and regressed aes/jpeg in 5 of 5 attempts.

## proposed by planner, iteration 29

Under multi-phase evaluation (LEGACY then PARALLEL_EVAL), any perturbation or non-monotonic search must take its accept/restore decision on full-STA state after the last phase has run, never at an intermediate phase boundary; print per-round post-PE WNS/TNS/DRV and committed/restored.

## proposed by planner, iteration 30

Moves that change a cell's logic implementation must match Liberty function expressions (never master names), print per-commit template/master/fanout/slew before and after, and be applied only as a final polish pass with the dual WNS floor.

## proposed by planner, iteration 31

Logic-restructuring moves must rank DRV count before WNS in acceptance and print per-design proposed/applied/rejected_drv counts; a move that never checks electrical legality (rejected_cap=0 while applying) is incomplete.

## proposed by planner, iteration 32

Any post-PARALLEL_EVAL structural operator must be committed only through a final-state arbitration against one outer checkpoint (DRV, WNS, TNS lexicographic plus per-endpoint guard) and must print per-arm proposed/applied/rejected counts and chosen arm.

## proposed by planner, iteration 33

Every post-PARALLEL_EVAL search phase must use one shared wall-time deadline (<=120 s, 20% reserved for validation) and print per-arm pulls/keeps/reward and deadline_hit.

## proposed by planner, iteration 34

Budgeted multi-stage sizing must print per-sweep cone size, stages resized, no_bigger_master count and predicted vs measured WNS gain; deadline expiry must keep the last accepted state.

## proposed by planner, iteration 35

Whole-strategy racing must restore one checkpoint between arms, verify after each restore that WNS, TNS and instance count equal the checkpoint exactly (print restore_check), use a shared deadline derived from the first arm's measured runtime, keep the best completed arm on expiry, and print per-arm wns/tns/drv/decile/secs/status plus the winner.

## Safety [fixed] — determinism (added 2026-12-14)
- No wall-clock time (std::chrono clocks, time(), clock()) or unseeded randomness in any decision, budget or
  deadline. Champion 33's 80 s deadline silently discarded its portfolio on busy machines, so its gains depended on
  machine load. Bound effort with deterministic counts (moves, STA queries, arms). Timing used only for log output
  must carry the comment `// timing-log-only`. The evaluator rejects violating patches before building them.
