"""Paper study: evaluate frozen binaries on a standard multi-PDK suite and produce publication tables.

Safe to run while the evolution loop is running: it never builds and never touches external/OpenROAD/src/rsz
or build/bin/openroad_evolved. It only uses build/bin/openroad_stock and build/bin/openroad_champion_<iter>.

    make study-prepare                 placed checkpoints + calibrated stressed SDC for every suite design
    make study-run CHAMPION=23         run every config x design x SDC variant (resumable, cached)
    make study-report CHAMPION=23      tables (md, csv, LaTeX) + plots into 13_paper_study/report_<iter>/

Configurations (04_benchmarks/study_suite.json):
  stock_default   stock repair_timing, default arguments
  stock_orfs      stock with each design's own ORFS repair settings (phases, margins, skip flags, tns %)
  stock_parallel  stock PARALLEL_EVAL policy at high effort
  stock_best      per design and variant, the best of the stock configs (oracle; strongest baseline)
  champion        evolved resizer, default arguments
  champion_orfs   evolved resizer with each design's ORFS settings
"""
from __future__ import annotations

import csv
import math
import os
from pathlib import Path
from typing import Any

from ..config import PATHS, Knobs
from ..util import log, now_iso, read_json, write_json, write_text

SUITE = PATHS.benchmarks / "study_suite.json"
OUT = PATHS.root / "13_paper_study"
ORFS_REPAIR_VARS = [  # mirrors ORFS util.tcl repair_timing_helper
    ("SETUP_SLACK_MARGIN", "-setup_margin", True), ("SETUP_MOVE_SEQUENCE", "-sequence", True),
    ("SETUP_REPAIR_PHASES", "-phases", True), ("TNS_END_PERCENT", "-repair_tns", True),
    ("SKIP_PIN_SWAP", "-skip_pin_swap", False), ("SKIP_GATE_CLONING", "-skip_gate_cloning", False),
    ("SKIP_BUFFER_REMOVAL", "-skip_buffer_removal", False), ("SKIP_LAST_GASP", "-skip_last_gasp", False),
    ("SKIP_VT_SWAP", "-skip_vt_swap", False), ("SKIP_CRIT_VT_SWAP", "-skip_crit_vt_swap", False),
    ("MATCH_CELL_FOOTPRINT", "-match_cell_footprint", False),
]


def suite() -> dict[str, Any]:
    return read_json(SUITE, {}) or {}


# ----------------------------------------------------------------------------------------- prepare

def orfs_repair_args(design_key: str) -> str:
    from ..eval.checkpoints import orfs_var
    args = ["-setup"]
    for var, flag, takes_value in ORFS_REPAIR_VARS:
        val = orfs_var(design_key, var).strip()
        if not val:
            continue
        if takes_value:
            if var == "SETUP_SLACK_MARGIN" and float(val) == 0:
                continue
            args += [flag, f'"{val}"' if " " in val else val]
        elif val not in ("0", ""):
            args.append(flag)
    if "-repair_tns" not in args:
        args += ["-repair_tns", "100"]
    return " ".join(args)


def prepare(knobs: Knobs, only: list[str] | None = None) -> None:
    from ..eval.checkpoints import calibrate_stress, make_checkpoint
    done, failed = [], []
    for d in suite()["designs"]:
        key = d["key"]
        if only and key not in only:
            continue
        ddir = PATHS.designs / key
        try:
            meta = read_json(ddir / "design.json") if (ddir / "placed.odb").exists() else None
            if meta is None:
                make_checkpoint(key, knobs, calibrate=True)
            elif "stressed" not in (meta.get("sdc") or {}):
                calibrate_stress(key, knobs)
            meta = read_json(ddir / "design.json")
            if "orfs_repair_args" not in meta:
                meta["orfs_repair_args"] = orfs_repair_args(key)
                write_json(ddir / "design.json", meta)
            done.append(key)
            log(f"study-prepare {key}: ready (orfs args: {meta['orfs_repair_args']})")
        except Exception as e:  # keep going; the report lists missing designs
            failed.append((key, str(e)[:200]))
            log(f"study-prepare {key}: FAILED {e}")
    write_json(OUT / "prepare_status.json", {"when": now_iso(), "ready": done, "failed": failed})


# ----------------------------------------------------------------------------------------- run

def _binary(kind: str, champion: int) -> Path:
    if kind == "stock":
        return PATHS.openroad_stock
    p = PATHS.build / "bin" / f"openroad_champion_{champion:04d}"
    if not p.exists():
        raise SystemExit(f"{p} missing: run `make test-champion` once for champion {champion} (it saves this binary)")
    return p


def run(knobs: Knobs, champion: int, configs: list[str] | None = None, variants: list[str] | None = None,
        only: list[str] | None = None, jobs: int = 3) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from ..eval.run_eval import load_design, run_one
    s = suite()
    cfgs = {k: v for k, v in s["configs"].items() if not configs or k in configs}
    # Fairness guard: if any champion config is requested, run ALL champion configs, so every stock setting
    # (e.g. a design's ORFS flags) has a champion counterpart with the same flags.
    if any(v["binary"] == "champion" for v in cfgs.values()):
        cfgs.update({k: v for k, v in s["configs"].items() if v["binary"] == "champion"})
    work = []
    for d in s["designs"]:
        if only and d["key"] not in only:
            continue
        try:
            des = load_design(d["key"])
        except FileNotFoundError:
            log(f"study-run: {d['key']} not prepared, skipped"); continue
        for variant in variants or s["variants"]:
            if not des.ready(variant):
                continue
            for cname, c in cfgs.items():
                out = _run_dir(cname, c, champion, d["key"], variant)
                if (read_json(out / "run.json", {}) or {}).get("ok"):
                    continue  # cached
                args = des.meta.get("orfs_repair_args", "-setup -repair_tns 100") if c["args"] == "@orfs" else c["args"]
                work.append((des, variant, cname, c, out, args))
    log(f"study-run: {len(work)} runs to do (champion {champion}, {jobs} parallel)")
    import dataclasses
    k_plain = dataclasses.replace(knobs, lec_enabled=False)
    k_lec = dataclasses.replace(knobs, lec_enabled=True)
    def one(w):
        des, variant, cname, c, out, args = w
        kk = k_lec if c["binary"] == "champion" else k_plain   # every evolved result gets a formal proof
        r = run_one(_binary(c["binary"], champion), des, variant, out, kk, repair_args=args, timeout=3600)
        if r.ok and kk.lec_enabled:
            from ..eval.lec import check
            v = check(out / "pre.v", out / "post.v", des.libs, out / "lec", timeout=kk.lec_timeout_s)
            write_json(out / "lec.json", v.as_dict())
            for f in ("pre.v", "post.v"):
                (out / f).unlink(missing_ok=True)
        return r
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        list(ex.map(one, work))


def _run_dir(cname: str, c: dict[str, Any], champion: int, key: str, variant: str) -> Path:
    tag = f"{cname}" if c["binary"] == "stock" else f"{cname}@{champion:04d}"
    return OUT / "runs" / tag / key.replace("/", "__") / variant


# ----------------------------------------------------------------------------------------- report

def _load(cname: str, c: dict[str, Any], champion: int, key: str, variant: str) -> dict[str, Any] | None:
    m = read_json(_run_dir(cname, c, champion, key, variant) / "metrics.json", {}) or {}
    r = read_json(_run_dir(cname, c, champion, key, variant) / "run.json", {}) or {}
    if not r.get("ok") or not m.get("post"):
        return None
    p, pre = m["post"], m["pre"]
    return {"wns": float(p["wns_setup"]), "tns": float(p["tns_setup"]), "viol": int(p.get("setup_violations", 0)),
            "area": float(p["area_um2"]), "hold": float(p["wns_hold"]), "drv": int(p.get("drv_slew", 0)) + int(p.get("drv_cap", 0)) + int(p.get("drv_fanout", 0)),
            "pre_wns": float(pre["wns_setup"]), "pre_tns": float(pre["tns_setup"]), "period": float(m.get("clock_period_ns", 0)),
            "runtime_s": float(m.get("repair_ms", 0)) / 1000.0, "args": r.get("repair_args", ""),
            "power": float(p.get("power_total", -1)), "buffers": int(p.get("buffers", 0))}


def _pct_better(new: float, ref: float) -> float | None:
    """Positive = new is better (less negative). None when the reference already meets timing."""
    if ref >= 0:
        return None
    return 100.0 * (new - ref) / abs(ref)


def _recovered(post: float, pre: float) -> float | None:
    """Share of pre-repair negative slack that repair removed (repair effectiveness)."""
    if pre >= 0:
        return None
    return 100.0 * (post - pre) / abs(pre)


def _gmean_ratio(vals: list[float]) -> float | None:
    """Geometric mean of improvement ratios |ref|/|new| reported as % better; robust to scale across PDKs."""
    rs = [v for v in vals if v is not None and v > -100.0]
    if not rs:
        return None
    logs = [math.log(1.0 / (1.0 - r / 100.0)) for r in rs if r < 100.0]
    if not logs:
        return None
    return 100.0 * (1.0 - math.exp(-sum(logs) / len(logs)))


def report(champion: int) -> Path:
    s = suite()
    cfgs = s["configs"]
    oracle_cfgs = s["stock_configs_for_oracle"]
    out = OUT / f"report_{champion:04d}"
    out.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    for d in s["designs"]:
        for variant in s["variants"]:
            res = {c: _load(c, cfgs[c], champion, d["key"], variant) for c in cfgs}
            stock = {c: res[c] for c in oracle_cfgs if res.get(c)}
            if not stock or not res.get("champion"):
                continue
            best_name = max(stock, key=lambda c: (stock[c]["wns"], stock[c]["tns"]))
            best = stock[best_name]
            base = res.get("stock_default") or best
            missing = [c for c, v in cfgs.items() if v["binary"] == "champion" and not res.get(c)]
            if missing:
                log(f"study-report: {d['key']}/{variant} lacks champion configs {missing}; row skipped (unfair otherwise)")
                continue
            ch = res["champion"]
            ch_best_name = max((c for c in ("champion", "champion_orfs", "champion_legacy_pe") if res.get(c)), key=lambda c: (res[c]["wns"], res[c]["tns"]))
            chb = res[ch_best_name]
            rows.append({
                "design": d["key"], "pdk": d["key"].split("/")[0], "role": d["role"], "variant": variant,
                "period": base["period"], "pre_wns": base["pre_wns"], "pre_tns": base["pre_tns"],
                "stock_wns": base["wns"], "stock_tns": base["tns"], "stock_viol": base["viol"],
                "best_stock_cfg": best_name, "best_wns": best["wns"], "best_tns": best["tns"],
                "champ_wns": ch["wns"], "champ_tns": ch["tns"], "champ_viol": ch["viol"],
                "champ_best_cfg": ch_best_name, "champb_wns": chb["wns"], "champb_tns": chb["tns"],
                "wns_vs_default": _pct_better(ch["wns"], base["wns"]), "tns_vs_default": _pct_better(ch["tns"], base["tns"]),
                "wns_vs_best": _pct_better(chb["wns"], best["wns"]), "tns_vs_best": _pct_better(chb["tns"], best["tns"]),
                "stock_recovered_tns": _recovered(base["tns"], base["pre_tns"]), "champ_recovered_tns": _recovered(ch["tns"], ch["pre_tns"]),
                "area_delta_pct": 100.0 * (ch["area"] - base["area"]) / base["area"] if base["area"] else 0.0,
                "hold_ok": ch["hold"] >= min(base["hold"], 0.0) - 0.005, "drv_delta": ch["drv"] - base["drv"],
                "fep_stock": base["viol"], "fep_best": best["viol"], "fep_champ": chb["viol"],
                "fep_vs_best_pct": (100.0 * (best["viol"] - chb["viol"]) / best["viol"]) if best["viol"] else None,
                "power_delta_pct": (100.0 * (chb["power"] - best["power"]) / best["power"]) if best["power"] > 0 and chb["power"] > 0 else None,
                "buffers_delta": chb["buffers"] - best["buffers"],
                "stock_runtime_s": base["runtime_s"], "champ_runtime_s": ch["runtime_s"],
            })
    if not rows:
        log("study-report: no complete rows yet"); return out
    with open(out / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    def fmt(x: float | None, nd: int = 1) -> str:
        return "closed" if x is None else f"{x:+.{nd}f}%"

    def summary(sel: list[dict[str, Any]], label: str) -> list[str]:
        """Median and win/tie/loss (|delta| > 0.5% counts) - robust to tiny-TNS outliers, nothing dropped."""
        if not sel:
            return []
        import statistics as st
        def med(k: str) -> str:
            v = [r[k] for r in sel if r[k] is not None]
            return f"{st.median(v):+.1f}%" if v else "closed"
        def wtl(k: str) -> str:
            v = [r[k] for r in sel if r[k] is not None]
            w = sum(1 for x in v if x > 0.5); l = sum(1 for x in v if x < -0.5)
            return f"{w}/{len(v) - w - l}/{l}"
        return [f"| {label} | {len(sel)} | {med('wns_vs_default')} ({wtl('wns_vs_default')}) | {med('tns_vs_default')} ({wtl('tns_vs_default')}) | "
                f"{med('wns_vs_best')} ({wtl('wns_vs_best')}) | {med('tns_vs_best')} ({wtl('tns_vs_best')}) | {med('fep_vs_best_pct')} | "
                f"{st.median(r['area_delta_pct'] for r in sel):+.2f}% | {med('power_delta_pct')} |"]
    lines = [f"# Paper study: evolved resizer (champion iteration {champion}) vs stock OpenROAD", "",
             f"Generated {now_iso()}. Improvements are positive when the evolved resizer is better. "
             "Aggregates are medians with win/tie/loss counts (a change counts if |delta| > 0.5%); no design is dropped. "
             "`vs best stock` compares the better of {champion, champion+ORFS args} against the best of "
             "{default, ORFS args, PARALLEL_EVAL/high} per design and variant (oracle baseline).", "",
             "## Summary (median, W/T/L)", "", "| group | runs | WNS vs default | TNS vs default | WNS vs best stock | TNS vs best stock | fewer violating endpoints vs best | area | power vs best |",
             "|---|---|---|---|---|---|---|---|---|"]
    for variant in s["variants"]:
        for role in ("train", "test"):
            lines += summary([r for r in rows if r["variant"] == variant and r["role"] == role], f"{role}, {variant} SDC")
        for pdk in sorted({r["pdk"] for r in rows}):
            lines += summary([r for r in rows if r["variant"] == variant and r["role"] == "test" and r["pdk"] == pdk], f"test {pdk}, {variant}")
    for variant in s["variants"]:
        lines += ["", f"## Per design, {variant} SDC", "",
                  "| design | role | period | WNS stock -> evolved | TNS stock -> evolved | WNS vs default | TNS vs default | best stock cfg | WNS vs best | TNS vs best | TNS recovered stock / evolved | area | runtime s stock / evolved |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in [r for r in rows if r["variant"] == variant]:
            lines.append(f"| {r['design']} | {r['role']} | {r['period']:.4g} | {r['stock_wns']:+.4g} -> {r['champ_wns']:+.4g} | {r['stock_tns']:+.4g} -> {r['champ_tns']:+.4g} | "
                         f"{fmt(r['wns_vs_default'])} | {fmt(r['tns_vs_default'])} | {r['best_stock_cfg']} | {fmt(r['wns_vs_best'])} | {fmt(r['tns_vs_best'])} | "
                         f"{fmt(r['stock_recovered_tns'],0)} / {fmt(r['champ_recovered_tns'],0)} | {r['area_delta_pct']:+.2f}% | {r['stock_runtime_s']:.0f} / {r['champ_runtime_s']:.0f} |")
    missing = [d["key"] for d in s["designs"] if not any(r["design"] == d["key"] for r in rows)]
    lines += ["", f"Designs without complete results yet: {', '.join(missing) or 'none'}", "",
              "Notes: pre-route (placement parasitics) timing, single deterministic run per point; runtimes measured while other jobs shared the machine.",
              "ASAP7 times are in ps, others in ns (percentages are unit-free)."]
    write_text(out / "REPORT.md", "\n".join(lines) + "\n")
    _latex(rows, out, champion, s["variants"])
    _plots(rows, out)
    _learning_curve(out)
    log(f"study-report: {out/'REPORT.md'} ({len(rows)} rows)")
    return out


def _latex(rows: list[dict[str, Any]], out: Path, champion: int, variants: list[str]) -> None:
    for variant in variants:
        sel = [r for r in rows if r["variant"] == variant]
        if not sel:
            continue
        t = ["\\begin{table}[t]", "\\centering", "\\small",
             f"\\caption{{Evolved resizer (iteration {champion}) vs.\\ stock OpenROAD, {variant} constraints. Positive = better.}}",
             "\\begin{tabular}{llrrrr}", "\\toprule", "Design & Split & $\\Delta$WNS (def.) & $\\Delta$TNS (def.) & $\\Delta$WNS (best) & $\\Delta$TNS (best)\\\\", "\\midrule"]
        f = lambda x: "--" if x is None else f"{x:+.1f}\\%"
        for r in sel:
            t.append(f"{r['design'].replace('_', '\\_')} & {r['role']} & {f(r['wns_vs_default'])} & {f(r['tns_vs_default'])} & {f(r['wns_vs_best'])} & {f(r['tns_vs_best'])}\\\\")
        t += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
        write_text(out / f"table_{variant}.tex", "\n".join(t) + "\n")


def _plots(rows: list[dict[str, Any]], out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for variant in sorted({r["variant"] for r in rows}):
        sel = [r for r in rows if r["variant"] == variant]
        fig, axes = plt.subplots(1, 2, figsize=(max(8, 0.55 * len(sel) + 4), 4), sharey=False)
        for ax, metric, title in ((axes[0], "wns_vs_best", "WNS vs best stock (%)"), (axes[1], "tns_vs_best", "TNS vs best stock (%)")):
            vals = [r[metric] or 0.0 for r in sel]
            colors = ["#4c72b0" if r["role"] == "train" else "#dd8452" for r in sel]
            ax.bar(range(len(sel)), vals, color=colors)
            ax.axhline(0, color="grey", lw=0.8)
            ax.set_xticks(range(len(sel)), [r["design"] for r in sel], rotation=70, fontsize=7)
            ax.set_title(f"{title}, {variant} SDC"); ax.grid(axis="y", alpha=0.3)
        from matplotlib.patches import Patch
        axes[1].legend(handles=[Patch(color="#4c72b0", label="train"), Patch(color="#dd8452", label="held-out test")], fontsize=8)
        fig.tight_layout(); fig.savefig(out / f"improvement_{variant}.png", dpi=150); plt.close(fig)


def _learning_curve(out: Path) -> None:
    """Score vs iteration with champion staircase, from the loop's lineage (training designs only)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ..knowledge.ledger import load_lineage
    its = [i for i in load_lineage().get("iterations", []) if i.get("score_vs_baseline") is not None]
    if not its:
        return
    xs = [i["iteration"] for i in its]
    ys = [float(i["score_vs_baseline"]) for i in its]
    best, stair = 0.0, []
    for i in its:
        if i.get("accepted"):
            best = max(best, float(i["score_vs_baseline"]))
        stair.append(best)
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.scatter(xs, ys, c=["#2ca02c" if i.get("accepted") else "#999999" for i in its], s=25, zorder=3, label="candidate (green = accepted)")
    ax.step(xs, stair, where="post", color="black", lw=1.5, label="champion")
    ax.axhline(0, color="grey", lw=0.8)
    ax.set_xlabel("iteration"); ax.set_ylabel("paired score vs stock (train)"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(out / "learning_curve.png", dpi=150); plt.close(fig)
