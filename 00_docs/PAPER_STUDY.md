# Paper study protocol

How the numbers for a publication are produced, what each claim rests on, and what is still missing.
Everything here is reproducible with `make study-prepare study-run study-report CHAMPION=<iter>`.

## Claim under test

An LLM multi-agent evolution loop, trained (evolved) on four Nangate45 designs, discovers changes to the
OpenROAD resizer's setup-repair algorithm that improve post-repair WNS and TNS on designs and technologies it
never saw, against stock OpenROAD's strongest repair settings, without area/hold/DRV regressions.

## Splits

| split | designs | used by the loop? |
|---|---|---|
| train | nangate45 gcd, aes, ibex, jpeg | yes (Tier A scoring) |
| test | nangate45 dynamic_node, tinyRocket; asap7 gcd, aes, ibex, jpeg, riscv32i, ethmac; sky130hd gcd, aes, jpeg, riscv32i | never (no numbers reach agents) |

Defined in `04_benchmarks/study_suite.json`. All designs are unmodified OpenROAD-flow-scripts (ORFS) designs.

## Inputs and constraints

- Placed checkpoint: ORFS synth -> floorplan -> global place -> repair_design -> detailed place, with
  `ENABLE_PLACE_REPAIR_TIMING=0` (repair_timing has not run yet).
- Two constraint sets per design:
  - `nominal`: the design's own ORFS SDC (the standard benchmark setting; main results table).
  - `stressed`: clock period scaled so stock repair leaves WNS ~ -8% of the period (repair-limited regime).

## Configurations compared

| name | binary | repair_timing arguments |
|---|---|---|
| stock_default | stock | `-setup -repair_tns 100` |
| stock_orfs | stock | each design's ORFS settings (phases, margins, skip flags, TNS %) |
| stock_parallel | stock | `-phases PARALLEL_EVAL -effort high` |
| **stock_best** | stock | per design and constraint set, the best of the three above (oracle baseline) |
| champion | evolved | `-setup -repair_tns 100` |
| champion_orfs | evolved | each design's ORFS settings |

The headline comparison is the better of {champion, champion_orfs} vs stock_best. stock_best is an oracle no
user has, which makes it a conservative baseline.

## Metrics

Post-repair WNS, TNS, violating endpoint count, area change, hold WNS, DRV count, repair runtime; share of the
pre-repair TNS that repair recovered. Percent improvements are positive when the evolved resizer is better and
"closed" when the reference already meets timing. Aggregates use geometric means of |ref|/|new| ratios so that
designs and PDKs with different scales are weighted equally.

## Outputs

`13_paper_study/report_<iter>/`: `REPORT.md` (summary + per-design tables), `results.csv`, `table_<variant>.tex`,
`improvement_<variant>.png` (train vs test bars), `learning_curve.png` (score per iteration with champion staircase).

## Known limitations / to do before submission

1. Pre-route only (placement parasitics). Validate the final champion through the full ORFS flow (CTS, global
   route, detailed route) on a subset and report post-route WNS/TNS.
2. Single deterministic run per point; add seed/placement perturbation runs to report variance.
3. Runtimes measured on a shared laptop; re-measure on an idle machine.
4. Ablations of the framework: no graph context, no memory/near-misses, single agent, no applicability repair.
5. Larger designs (swerv, black_parrot, ariane) once runtime allows.
6. Clear algorithm write-up of each champion step (13: bottleneck TNS recovery; 20: ILS slack reclamation;
   23: critical-sink load shielding) with comparison to prior sizing/buffering literature.
Excluded: nangate45/picorv32, asap7/uart and sky130hd/ibex (their ORFS synthesis needs the Yosys slang plugin, unavailable here).
