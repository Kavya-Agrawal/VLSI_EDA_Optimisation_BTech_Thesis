"""Evaluate one rsz tree end to end: build -> gates -> benchmark runs -> compare with baseline and champion.

Writes everything under 06_evolved_results/<tag>/:
  build.json, gates/, runs/<design>/<variant>_r<k>/, aggregate.json, verdict_vs_baseline.json,
  verdict_vs_champion.json, paths_attribution.json, summary.md
Returns the Verdict against the champion (the acceptance decision)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..config import PATHS, Knobs, designs_for_tier
from ..util import log, now_iso, read_json, write_json, write_text
from .baseline import load_baseline
from .build import BuildResult, build_candidate
from .gates import GateResult, run_gates
from .paths import attribute, diff_against, render_markdown
from .run_eval import aggregate, run_suite
from .score import Verdict, judge_for, summarize


@dataclass
class CandidateEval:
    tag: str
    out_dir: Path
    build: BuildResult | None
    gates: GateResult | None
    aggregate: dict[str, Any]
    vs_baseline: Verdict
    vs_champion: Verdict
    attribution: dict[str, Any]

    @property
    def accepted(self) -> bool:
        return self.vs_champion.accepted


# Hidden validation runs go to PATHS.val_hidden (15_validation_hidden, or the active box's private copy):
# never readable by agents (not under their add_dirs).


def _hidden_validation(binary: Path, val_keys: list[str], variant: str, knobs: Knobs, tag: str, replicates: int) -> tuple[bool, str]:
    """Generalisation gate: a candidate that wins on training must not be worse than the champion on validation
    designs. Agents only ever see PASS/FAIL, never per-design numbers, so they cannot fit to validation."""
    base = {k: v for k, v in (load_baseline().get("variants", {}).get(variant, {})).items() if k in val_keys and v.get("ok")}
    champ = {k: v for k, v in (champion_aggregate(variant) or {}).items() if k in val_keys} or base
    out = PATHS.val_hidden / tag
    runs = run_suite(binary, val_keys, variant, out / "runs", knobs, replicates=replicates)
    agg = aggregate(runs)
    lec = run_lec_for_runs(runs, knobs, out / "lec") if knobs.lec_enabled else {}
    v = judge_for(knobs)(agg, champ, knobs, require_gain=False)
    worst = min((d["score"] for d in v.per_design.values()), default=0.0)
    bad_lec = [k for k, r in lec.items() if r["status"] == "not_equivalent"]
    guard = [r for r in v.reasons if "failed" in r or "DRV" in r or "hold" in r or "placement" in r]
    ok = (not bad_lec and not guard and v.score >= -knobs.val_tolerance and worst >= -knobs.max_design_regression)
    write_json(out / "validation.json", {"ok": ok, "score": v.score, "worst": worst, "per_design": v.per_design,
                                         "reasons": v.reasons, "lec": lec, "when": now_iso()})
    msg = ("hidden validation PASS: not worse than the champion on unseen validation designs" if ok else
           "hidden validation FAIL: the gain does not carry over to unseen validation designs (generalisation); "
           "make the mechanism scale-free / library-agnostic rather than tuned to the training designs")
    log(f"candidate {tag}: {msg} (score {v.score:+.5f}, worst design {worst:+.5f})")
    return ok, msg


NONDETERMINISM = __import__("re").compile(
    r"steady_clock|system_clock|high_resolution_clock|\bclock\(\)|\btime\(\s*(nullptr|NULL|0)\s*\)|gettimeofday|"
    r"std::random_device|\brand\(\)|srand\(|std::chrono::seconds|std::chrono::milliseconds")


def determinism_violations(rsz_dir: Path) -> list[str]:
    """Lines ADDED by the candidate (vs the original rsz) that use wall-clock time or unseeded randomness.
    Such code makes results depend on machine load (champion 33 had an 80 s deadline that silently discarded
    its work on busy machines). Logging-only timing must be marked with the comment `// timing-log-only`."""
    import subprocess
    diff = subprocess.run(["diff", "-ruN", str(PATHS.rsz_snapshot), str(rsz_dir)], capture_output=True, text=True).stdout
    hits = []
    for line in diff.splitlines():
        if line.startswith("+") and not line.startswith("+++") and NONDETERMINISM.search(line) and "timing-log-only" not in line:
            hits.append(line[1:].strip()[:120])
    return hits


def run_lec_for_runs(runs, knobs: Knobs, out: Path) -> dict[str, dict[str, Any]]:
    """Formal equivalence (pre vs post repair netlist) for each successful run, in parallel."""
    from concurrent.futures import ThreadPoolExecutor
    from .lec import check
    from .run_eval import load_design
    todo = [r for r in runs if r.ok and (r.out_dir / "pre.v").exists() and (r.out_dir / "post.v").exists()]
    def one(r):
        d = load_design(r.design)
        return r.design, check(r.out_dir / "pre.v", r.out_dir / "post.v", d.libs, out / r.design.replace("/", "__"),
                               timeout=knobs.lec_timeout_s).as_dict()
    import os
    with ThreadPoolExecutor(max_workers=max(1, int(os.environ.get("LEC_JOBS", "4")))) as ex:
        res = dict(ex.map(one, todo))
    write_json(out / "lec_summary.json", res)
    for r in todo:  # netlists are large and fully reproducible; keep only the verdicts
        for f in ("pre.v", "post.v"):
            try:
                (r.out_dir / f).unlink()
            except FileNotFoundError:
                pass
    return res


def champion_aggregate(variant: str) -> dict[str, Any] | None:
    """The champion's most recent evaluation on this variant (falls back to baseline when champion == original)."""
    rec = read_json(PATHS.evolved / "champion.json", {}) or {}
    agg_path = rec.get("aggregate_path")
    if agg_path and Path(agg_path).exists():
        return read_json(Path(agg_path), {}).get(variant)
    return None


def evaluate_rsz_tree(rsz_dir: Path, knobs: Knobs, *, tier: str = "A", replicates: int = 2, tag: str = "manual",
                      skip_build: bool = False, skip_gates: bool = False, design_keys: list[str] | None = None,
                      results_root: Path | None = None) -> Verdict:
    ce = evaluate(rsz_dir, knobs, tier=tier, replicates=replicates, tag=tag, skip_build=skip_build,
                  skip_gates=skip_gates, design_keys=design_keys, results_root=results_root)
    print(summarize(ce.vs_champion))
    return ce.vs_champion


def evaluate(rsz_dir: Path, knobs: Knobs, *, tier: str = "A", replicates: int = 2, tag: str = "manual",
             skip_build: bool = False, skip_gates: bool = False, design_keys: list[str] | None = None,
             results_root: Path | None = None, val_keys: list[str] | None = None) -> CandidateEval:
    rsz_dir = Path(rsz_dir).resolve()
    out = (results_root or PATHS.results) / tag
    out.mkdir(parents=True, exist_ok=True)
    variant = knobs.sdc_variant
    keys = design_keys or designs_for_tier(tier)
    base = load_baseline().get("variants", {}).get(variant, {})
    base = {k: v for k, v in base.items() if k in keys and v.get("ok")}
    if not base:
        raise SystemExit(f"no baseline for variant {variant!r} and tier {tier}; run `make baseline`")

    nd = determinism_violations(rsz_dir)
    if nd:
        v = Verdict(False, 0.0, ["non-deterministic code (wall-clock time or unseeded randomness in decisions): " + nd[0]
                                 + ("" if len(nd) == 1 else f" (+{len(nd)-1} more)") + "; use deterministic work budgets"])
        write_json(out / "verdict_vs_champion.json", v.as_dict())
        write_text(out / "summary.md", f"# {tag}\n\nREJECTED: non-deterministic code\n\n" + "\n".join(f"- `{h}`" for h in nd[:20]) + "\n")
        log(f"candidate {tag}: REJECT non-deterministic code ({len(nd)} lines)")
        return CandidateEval(tag, out, None, None, {}, v, v, {})
    build: BuildResult | None = None
    if not skip_build:
        build = build_candidate(rsz_dir, knobs, tag=tag)
        write_json(out / "build.json", {"ok": build.ok, "seconds": build.seconds, "errors": build.errors, "warnings": build.warnings[:50], "log": str(build.log_path)})
        if not build.ok:
            v = Verdict(False, 0.0, ["build failed: " + (build.errors[0] if build.errors else "see build log")])
            write_json(out / "verdict_vs_champion.json", v.as_dict())
            write_text(out / "summary.md", f"# {tag}\n\nBUILD FAILED\n\n```\n{build.diagnostics()}\n```\n")
            return CandidateEval(tag, out, build, None, {}, v, v, {})
    binary = PATHS.openroad_evolved
    if not binary.exists():
        raise SystemExit(f"{binary} missing; build first")

    gates: GateResult | None = None
    if not skip_gates:
        gates = run_gates(rsz_dir, binary, knobs, out / "gates")
        if not gates.passed:
            v = Verdict(False, 0.0, ["gates failed: " + "; ".join([f"{k}={s}" for k, s in {**gates.unit_tests, **gates.smoke_tests}.items() if s not in ("ok", "PASSED", "missing", "MISSING")][:5])])
            write_json(out / "verdict_vs_champion.json", v.as_dict())
            write_text(out / "summary.md", f"# {tag}\n\nGATES FAILED\n\n```\n{gates.report()}\n```\n")
            return CandidateEval(tag, out, build, gates, {}, v, v, {})

    runs = run_suite(binary, keys, variant, out / "runs", knobs, replicates=replicates)
    agg = aggregate(runs)
    write_json(out / "aggregate.json", {variant: agg, "tier": tier, "replicates": replicates, "when": now_iso(), "rsz_dir": str(rsz_dir)})

    lec_summary = run_lec_for_runs(runs, knobs, out / "lec") if knobs.lec_enabled else {}
    vs_base = judge_for(knobs)(agg, base, knobs, require_gain=False)
    champ = {k: v for k, v in (champion_aggregate(variant) or {}).items() if k in keys} or base   # training designs only
    vs_champ = judge_for(knobs)(agg, champ, knobs, require_gain=True)
    for key, lr in lec_summary.items():
        if lr["status"] == "not_equivalent":
            msg = f"{key}: NOT logically equivalent to the input netlist ({lr['detail']})"
            vs_champ.reasons.append(msg); vs_champ.accepted = False; vs_base.reasons.append(msg)
        elif lr["status"] != "equivalent":
            msg = f"{key}: LEC {lr['status']} ({lr['detail']})"
            if knobs.lec_reject_unknown:
                vs_champ.reasons.append(msg); vs_champ.accepted = False
            vs_base.reasons.append("warning: " + msg)
    # Was the new logic exercised at all? (coder is required to print RSZ_EVOLVE <name> fired=<n>)
    counters = {k: a.get("evolve_counters", {}) for k, a in agg.items() if a.get("ok")}
    total_fired = sum(sum(c.values()) for c in counters.values())
    # Counters named *_applied count netlist changes actually committed by the new logic. If the coder
    # provided any, they decide applicability (evaluation counts alone do not prove the mechanism acted).
    # Counters inherited from the champion's code are not evidence that the NEW mechanism acted: only count
    # *_applied counters whose names the champion does not already print.
    champ_names: set[str] = set()
    for a in (champion_aggregate(variant) or {}).values():
        champ_names.update((a or {}).get("evolve_counters", {}).keys())
    applied = {k: {n: v for n, v in c.items() if n.endswith("_applied") and n not in champ_names} for k, c in counters.items()}
    has_applied = any(applied.values())  or any(n.endswith("_applied") for c in counters.values() for n in c)
    if has_applied:
        total_fired = sum(sum(c.values()) for c in applied.values())
    if counters and not any(counters.values()):
        note = "instrumentation missing: no RSZ_EVOLVE counter lines printed, cannot tell if the new logic ran"
    elif counters and total_fired == 0:
        note = ("new logic never fired on any design (all *_applied counters are 0: it evaluated options but never changed the netlist)"
                if has_applied else "new logic never fired on any design (all RSZ_EVOLVE counters are 0): hypothesis is inapplicable here")
    else:
        note = ""
    # No-op detection: identical numbers AND identical move counts on every design = the changed code altered no
    # committed decision on this harness (it is not on the executed path, or its effect is always overridden).
    def _same(a: dict, r: dict) -> bool:
        keys = ("wns_setup", "tns_setup", "area_um2")
        pa, pr = a.get("post", {}), r.get("post", {})
        return (all(abs(float(pa[k]["mean"]) - float(pr[k]["mean"])) < 1e-12 for k in keys if k in pa and k in pr)
                and (a.get("repair_stats") or {}) == (r.get("repair_stats") or {}))
    compared = [k for k in champ if (agg.get(k) or {}).get("ok") and (champ.get(k) or {}).get("ok")]
    if compared and all(_same(agg[k], champ[k]) for k in compared):
        msg = ("candidate is BIT-IDENTICAL to the reference on every design (same WNS/TNS/area and the same count of "
               "every repair move): the changed code did not alter a single committed decision on this harness. "
               "Target code that is actually executed by this box's harness (see the dossier's 'executed path').")
        vs_champ.reasons.append(msg); vs_champ.accepted = False; vs_base.reasons.append(msg)
    # Runtime gate (CPU time, load-independent): a faster-QoR candidate that takes much longer is not acceptable.
    cpu_pairs = {k: ((agg.get(k) or {}).get("cpu_s") or {}).get("mean") for k in champ}
    cpu_ref = {k: ((champ.get(k) or {}).get("cpu_s") or {}).get("mean") for k in champ}
    both = [k for k in champ if cpu_pairs.get(k) and cpu_ref.get(k)]
    if both:
        total = sum(cpu_pairs[k] for k in both) / max(1e-9, sum(cpu_ref[k] for k in both))
        for k in both:
            if k in vs_champ.per_design:
                vs_champ.per_design[k]["cpu_ratio"] = cpu_pairs[k] / cpu_ref[k]
        msg = f"CPU time vs reference: x{total:.2f} total (" + ", ".join(f"{k} x{cpu_pairs[k]/cpu_ref[k]:.2f}" for k in both) + ")"
        vs_base.reasons.append("info: " + msg)
        if knobs.max_cpu_ratio > 0 and total > knobs.max_cpu_ratio:
            vs_champ.reasons.append(f"runtime: {msg} exceeds the limit x{knobs.max_cpu_ratio:.2f}"); vs_champ.accepted = False
        if knobs.max_cpu_ratio_design > 0:
            slow = [k for k in both if cpu_ref[k] >= 20 and cpu_pairs[k] / cpu_ref[k] > knobs.max_cpu_ratio_design]
            for k in slow:
                vs_champ.reasons.append(f"runtime: {k} CPU x{cpu_pairs[k]/cpu_ref[k]:.2f} vs reference (limit x{knobs.max_cpu_ratio_design:.2f})")
                vs_champ.accepted = False
    elif knobs.max_cpu_ratio > 0:
        vs_base.reasons.append("warning: runtime gate skipped (no CPU time for candidate or reference; re-run the baseline on Linux)")
    if note.startswith("new logic never fired"):
        vs_champ.reasons.append(note); vs_champ.accepted = False
        vs_base.reasons.append(note)
    elif note:  # missing instrumentation: warn only, the measured numbers still decide
        vs_base.reasons.append("warning: " + note)
    write_json(out / "evolve_counters.json", {"per_design": counters, "total_fired": total_fired, "applied_only": has_applied,
                                               "repair_stats": {k: a.get("repair_stats", {}) for k, a in agg.items()},
                                               "baseline_repair_stats": {k: (b.get("repair_stats") or {}) for k, b in base.items()}})
    if vs_champ.accepted and val_keys:
        ok, msg = _hidden_validation(binary, val_keys, variant, knobs, tag, replicates)
        if not ok:
            vs_champ.reasons.append(msg); vs_champ.accepted = False
        vs_base.reasons.append(("warning: " if not ok else "") + msg)
    write_json(out / "verdict_vs_baseline.json", vs_base.as_dict())
    write_json(out / "verdict_vs_champion.json", vs_champ.as_dict())

    attribution: dict[str, Any] = {}
    md = [f"# Candidate `{tag}`", "", f"tier {tier}, variant `{variant}`, replicates {replicates}, evaluated {now_iso()}", "",
          "## Verdict vs champion", "", "```", summarize(vs_champ), "```", "", "## Verdict vs baseline (stock OpenROAD)", "", "```", summarize(vs_base), "```", "",
          "## Formal logical equivalence (pre vs post repair, Yosys + ABC dprove)", "",
          *[f"- {k}: **{v['status']}** ({v['detail']}, {v['seconds']:.0f}s)" for k, v in lec_summary.items()], "",
          "## Did the new logic run? (RSZ_EVOLVE counters per design)", "",
          *[f"- {k}: {c or 'no counter lines'}  | moves {agg[k].get('repair_stats', {})} vs baseline {(base.get(k) or {}).get('repair_stats', {})}" for k, c in counters.items()], "",
          "## Worst paths after repair (candidate)", ""]
    for key, a in agg.items():
        if not a.get("ok"):
            md.append(f"### {key}\n\nFAILED: {a.get('error')}\n"); continue
        attr = attribute(Path(a["dirs"][0]), a["period_ns"])
        ref_dirs = (base.get(key) or {}).get("dirs") or []
        diff = diff_against(Path(a["dirs"][0]), Path(ref_dirs[0])) if ref_dirs else None
        attribution[key] = {"attribution": attr, "diff_vs_baseline": diff}
        md.append(render_markdown(key, attr, diff))
    write_json(out / "paths_attribution.json", attribution)
    if gates:
        md += ["## Gates", "", "```", gates.report(), "```", ""]
    if build:
        md += ["## Build", "", f"{build.seconds:.0f} s, {len(build.warnings)} warnings", ""]
    write_text(out / "summary.md", "\n".join(md))
    log(f"candidate {tag}: {'ACCEPT' if vs_champ.accepted else 'REJECT'} score={vs_champ.score:+.5f} (vs baseline {vs_base.score:+.5f})")
    return CandidateEval(tag, out, build, gates, agg, vs_base, vs_champ, attribution)
