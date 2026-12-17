"""`python -m rszevolve <command>` — every Makefile target calls one of these."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import PATHS, Knobs, designs_for_tier
from .util import log


def _knobs(args: argparse.Namespace) -> Knobs:
    return Knobs.load(overrides={k: getattr(args, k, None) for k in ("repair_timing_args", "path_count", "sdc_variant")})


def cmd_checkpoints(args: argparse.Namespace) -> int:
    from .eval.checkpoints import make_tier
    make_tier(args.tier, _knobs(args), only=args.only, force=args.force, calibrate=not args.no_calibrate)
    return 0


def cmd_baseline(args: argparse.Namespace) -> int:
    from .eval.baseline import run_baseline
    variants = tuple(args.variants.split(",")) if args.variants else ("stressed", "nominal")
    run_baseline(args.tier, _knobs(args), replicates=args.replicates, variants=variants, only=args.only)
    return 0


def cmd_evaluate(args: argparse.Namespace) -> int:
    from .eval.candidate import evaluate_rsz_tree
    v = evaluate_rsz_tree(Path(args.rsz).resolve(), _knobs(args), tier=args.tier, replicates=args.replicates, tag=args.tag,
                          skip_build=args.skip_build)
    return 0 if v.accepted or args.no_fail else 1


def cmd_graphify(args: argparse.Namespace) -> int:
    from .context.graphify_run import run_graphify
    return run_graphify(scope=args.scope, knobs=_knobs(args))


def cmd_context(args: argparse.Namespace) -> int:
    from .context.build_context import build_context
    return build_context(_knobs(args), only=args.only)


def cmd_evolve(args: argparse.Namespace) -> int:
    from .orchestrator import evolve
    return evolve(iterations=args.iterations, budget_usd=args.budget_usd, max_tokens=args.max_tokens, tier=args.tier,
                  replicates=args.replicates, resume=args.resume, knobs=_knobs(args), cluster=args.cluster)


def cmd_test(args: argparse.Namespace) -> int:
    from .eval.test_set import test_baseline, test_champion
    if args.baseline_only:
        test_baseline(_knobs(args)); return 0
    return test_champion(_knobs(args))


def cmd_study(args: argparse.Namespace) -> int:
    from .study import study
    k = _knobs(args)
    if args.action == "prepare":
        study.prepare(k, only=args.only)
    elif args.action == "run":
        study.run(k, args.champion, configs=args.configs, variants=args.variants, only=args.only, jobs=args.jobs)
    else:
        study.report(args.champion)
    return 0


def cmd_rebase_champion(args: argparse.Namespace) -> int:
    """Re-measure the current champion under the current evaluation knobs (e.g. after changing repair_timing_args)
    so champion comparisons stay apples-to-apples. Uses the saved champion binary; never builds."""
    from .eval.run_eval import aggregate, run_suite
    from .knowledge.ledger import champion_record
    from .util import read_json, write_json, now_iso
    k = _knobs(args)
    rec = champion_record(); it = int(rec.get("iteration", 0))
    binary = PATHS.openroad_stock if it == 0 else PATHS.build / "bin" / f"openroad_champion_{it:04d}"
    if not binary.exists():
        print(f"{binary} missing: run make test-champion first"); return 1
    out = PATHS.results / f"champion_{it:04d}_rebase_{now_iso()[:10]}"
    runs = run_suite(binary, designs_for_tier(args.tier), k.sdc_variant, out / "runs", k, replicates=1)
    agg = aggregate(runs)
    write_json(out / "aggregate.json", {k.sdc_variant: agg, "repair_args": k.repair_timing_args, "when": now_iso(), "rebased_from": rec.get("aggregate_path")})
    rec.setdefault("rebase_history", []).append({"from": rec.get("aggregate_path"), "to": str(out / "aggregate.json"), "repair_args": k.repair_timing_args, "when": now_iso()})
    rec["aggregate_path"] = str(out / "aggregate.json")
    write_json(PATHS.evolved / "champion.json", rec)
    print(f"champion {it} rebased under '{k.repair_timing_args}' -> {out}")
    return 0


def cmd_lec(args: argparse.Namespace) -> int:
    """Formally verify a champion (or stock) binary on a set of designs: repair, write netlists, prove equivalence."""
    import dataclasses
    from .eval.candidate import run_lec_for_runs
    from .eval.run_eval import run_suite
    from .util import write_json, write_text, now_iso
    k = _knobs(args); k = dataclasses.replace(k, lec_enabled=True)
    binary = PATHS.openroad_stock if args.champion == 0 else PATHS.build / "bin" / f"openroad_champion_{args.champion:04d}"
    if not binary.exists():
        print(f"{binary} missing (run make test-champion)"); return 1
    if args.suite:
        from .study.study import suite
        keys = [d["key"] for d in suite()["designs"]]
    else:
        keys = designs_for_tier(args.tier)
    out = PATHS.root / "14_lec_results" / (f"champion_{args.champion:04d}" if args.champion else "stock")
    runs = run_suite(binary, keys, k.sdc_variant, out / "runs", k, replicates=1)
    res = run_lec_for_runs(runs, k, out / "lec")
    lines = [f"# Formal equivalence: {'champion ' + str(args.champion) if args.champion else 'stock'} ({now_iso()})", "",
             "Pre-repair vs post-repair netlist, Yosys (Liberty functions) + ABC dprove.", "",
             "| design | status | detail | seconds | registers/AIG |", "|---|---|---|---|---|"]
    for key in keys:
        v = res.get(key)
        lines.append(f"| {key} | {v['status'] if v else 'not run'} | {v['detail'] if v else ''} | {v['seconds']:.0f} | {v['stats'].split(':',1)[-1].strip() if v else ''} |" if v else f"| {key} | not run | | | |")
    write_text(out / "SUMMARY.md", "\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if all(v["status"] != "not_equivalent" for v in res.values()) else 1


def cmd_postroute(args: argparse.Namespace) -> int:
    from . import postroute
    designs = args.designs or designs_for_tier(args.tier)
    variants = args.variant.split(",")
    if args.report_only:
        for v in variants:
            postroute.report(args.champion, v, designs)
        return 0
    return postroute.main(args.champion, designs, variant=variants, jobs=args.jobs, timeout=args.timeout, threads=args.threads)


def cmd_report(args: argparse.Namespace) -> int:
    from .report.summary import print_report
    print_report()
    return 0


def cmd_viz(args: argparse.Namespace) -> int:
    from .report.viz import render_all
    render_all()
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    from .report.summary import print_status
    print_status()
    return 0


def cmd_box(args: argparse.Namespace) -> int:
    """Isolated algorithm boxes: one evolution loop per Resizer algorithm (see rszevolve/boxes)."""
    from .boxes.registry import check_ownership, get_box, load_registry, use_box
    act = args.action
    if act == "init":
        from .boxes.init import init_boxes
        init_boxes(force=args.force); return 0
    if act in ("list", "status"):
        from .util import read_json
        reg = load_registry()
        bad = check_ownership(list(reg.values()), PATHS.rsz_snapshot)
        for b in reg.values():
            champ = read_json(b.dir / "champion" / "champion.json", {}) or {}
            lin = read_json(b.dir / "champion" / "lineage.json", {}) or {}
            n_it = len(lin.get("iterations", []))
            print(f"{b.id:18s} {b.status:12s} {b.layout:7s} owns {len(b.owned_files(PATHS.rsz_snapshot)):3d} files  "
                  f"champion {b.champion_label or ('iter ' + str(champ.get('iteration', 0)) if champ else '-'):28s} "
                  f"iterations {n_it if b.layout != 'legacy' else '(legacy loop)'}  designs {b.designs or '-'}")
        print("ownership:", "OK (disjoint)" if not bad else f"CONFLICTS {bad}")
        return 0
    if act == "compose":
        from .boxes.compose import binary_for, compose, parse_switches
        sw = parse_switches(args.switches)
        if args.build:
            print(binary_for(sw, _knobs(args), rebuild=args.force))
        else:
            print(compose(sw))
        return 0
    box = get_box(args.box)
    knobs = box.harness_knobs(_knobs(args))
    if act == "checkpoints":
        from .eval.checkpoints import STAGES, make_stage_tier
        if knobs.checkpoint not in STAGES:
            raise SystemExit(f"{box.id} uses the '{knobs.checkpoint}' checkpoint: use `rszevolve checkpoints`")
        keys = args.only or list(dict.fromkeys(designs_for_tier("A") + designs_for_tier("VAL") + designs_for_tier("TEST")))
        done, failed = make_stage_tier(keys, knobs.checkpoint, knobs, force=args.force, jobs=args.jobs)
        return 1 if failed and not done else 0
    with use_box(box):
        if act == "baseline":
            from .boxes.report import run_box_baseline
            frozen = PATHS.baseline / "FROZEN"
            if frozen.exists() and not args.force:
                log(f"{box.id}: baseline is frozen ({frozen}: an evolution run depends on it); use --force to redo")
                return 0
            run_box_baseline(box, knobs, replicates=args.replicates, only=args.only); return 0
        if act == "evolve":
            from .orchestrator import evolve
            tier = args.tier or ("BOX" if box.designs else "A")
            return evolve(iterations=args.iterations, budget_usd=args.budget_usd, max_tokens=args.max_tokens, tier=tier,
                          replicates=args.replicates, resume=args.resume, knobs=knobs, cluster=box.cluster)
        if act == "evaluate":
            from .eval.candidate import evaluate_rsz_tree
            tier = args.tier or ("BOX" if box.designs else "A")
            v = evaluate_rsz_tree(Path(args.rsz).resolve(), knobs, tier=tier, replicates=args.replicates, tag=args.tag)
            return 0 if v.accepted else 1
    raise SystemExit(f"unknown box action {act}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="rszevolve", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("checkpoints", help="ORFS up to detailed placement -> 04_benchmarks/designs")
    s.add_argument("--tier", default="A"); s.add_argument("--only", nargs="*"); s.add_argument("--force", action="store_true")
    s.add_argument("--no-calibrate", action="store_true"); s.set_defaults(fn=cmd_checkpoints)

    s = sub.add_parser("baseline", help="stock openroad on checkpoints -> 05_baseline_results")
    s.add_argument("--tier", default="A"); s.add_argument("--replicates", type=int, default=3); s.add_argument("--only", nargs="*")
    s.add_argument("--variants", default=None, help="comma list, default stressed,nominal"); s.set_defaults(fn=cmd_baseline)

    s = sub.add_parser("evaluate", help="build + gate + evaluate an rsz tree against baseline/champion")
    s.add_argument("--rsz", required=True); s.add_argument("--tier", default="A"); s.add_argument("--replicates", type=int, default=2)
    s.add_argument("--tag", default="manual"); s.add_argument("--skip-build", action="store_true"); s.add_argument("--no-fail", action="store_true")
    s.set_defaults(fn=cmd_evaluate)

    s = sub.add_parser("graphify", help="knowledge graphs into 08_graphify")
    s.add_argument("--scope", default="all", choices=["all", "full", "rsz"]); s.set_defaults(fn=cmd_graphify)

    s = sub.add_parser("context", help="generate 09_agent_context")
    s.add_argument("--only", nargs="*", help="subset: big_picture files algorithms clusters glossary"); s.set_defaults(fn=cmd_context)

    s = sub.add_parser("evolve", help="run the plan->code->build->evaluate loop")
    s.add_argument("--iterations", type=int, default=1); s.add_argument("--budget-usd", type=float, default=0.0)
    s.add_argument("--max-tokens", type=int, default=0); s.add_argument("--tier", default="A"); s.add_argument("--replicates", type=int, default=2)
    s.add_argument("--resume", action="store_true"); s.add_argument("--cluster", default=None, help="force a cluster for the next iteration")
    s.set_defaults(fn=cmd_evolve)

    s = sub.add_parser("test", help="held-out TEST designs: champion vs stock (never shown to agents)")
    s.add_argument("--baseline-only", action="store_true"); s.set_defaults(fn=cmd_test)

    s = sub.add_parser("study", help="paper study on the multi-PDK suite (frozen binaries; safe during evolution)")
    s.add_argument("action", choices=["prepare", "run", "report"]); s.add_argument("--champion", type=int, default=0)
    s.add_argument("--only", nargs="*"); s.add_argument("--configs", nargs="*"); s.add_argument("--variants", nargs="*")
    s.add_argument("--jobs", type=int, default=3); s.set_defaults(fn=cmd_study)

    s = sub.add_parser("rebase-champion", help="re-measure champion under current eval knobs (apples-to-apples)")
    s.add_argument("--tier", default="A"); s.set_defaults(fn=cmd_rebase_champion)

    s = sub.add_parser("lec", help="formally verify a champion binary (pre vs post repair equivalence)")
    s.add_argument("--champion", type=int, default=0); s.add_argument("--tier", default="A"); s.add_argument("--suite", action="store_true")
    s.set_defaults(fn=cmd_lec)

    s = sub.add_parser("postroute", help="full ORFS flow (to detailed route) with stock vs champion; sign-off QoR")
    s.add_argument("--champion", type=int, required=True); s.add_argument("--designs", nargs="*")
    s.add_argument("--tier", default="TEST"); s.add_argument("--variant", default="nominal", help="nominal, stressed, or nominal,stressed")
    s.add_argument("--jobs", type=int, default=2); s.add_argument("--timeout", type=int, default=6 * 3600)
    s.add_argument("--threads", type=int, default=None, help="NUM_CORES per flow (default cores/jobs)")
    s.add_argument("--report-only", action="store_true"); s.set_defaults(fn=cmd_postroute)

    s = sub.add_parser("box", help="isolated per-algorithm evolution boxes (20_boxes/)")
    s.add_argument("action", choices=["list", "status", "init", "checkpoints", "baseline", "compose", "evolve", "evaluate"])
    s.add_argument("box", nargs="?", default=None, help="box id, e.g. B03_HOLD or HOLD")
    s.add_argument("--switches", default=None, help="compose: 'B01_SETUP=1,HOLD=1' or a name from SWITCHES.json")
    s.add_argument("--build", action="store_true", help="compose: also build (cached) build/bin/openroad_cfg_<hash>")
    s.add_argument("--force", action="store_true"); s.add_argument("--only", nargs="*"); s.add_argument("--jobs", type=int, default=4)
    s.add_argument("--replicates", type=int, default=2); s.add_argument("--iterations", type=int, default=1)
    s.add_argument("--budget-usd", type=float, default=0.0); s.add_argument("--max-tokens", type=int, default=0)
    s.add_argument("--tier", default=None, help="default: the box's training designs (after `box baseline`)")
    s.add_argument("--resume", action="store_true"); s.add_argument("--rsz", default=None); s.add_argument("--tag", default="manual")
    s.set_defaults(fn=cmd_box)

    for name, fn in (("report", cmd_report), ("viz", cmd_viz), ("status", cmd_status)):
        s = sub.add_parser(name); s.set_defaults(fn=fn)

    for s_ in sub.choices.values():
        s_.add_argument("--repair-timing-args", dest="repair_timing_args", default=None)
        s_.add_argument("--path-count", dest="path_count", type=int, default=None)
        s_.add_argument("--sdc-variant", dest="sdc_variant", default=None)

    args = p.parse_args(argv)
    try:
        return int(args.fn(args) or 0)
    except KeyboardInterrupt:
        log("interrupted")
        return 130


if __name__ == "__main__":
    sys.exit(main())
