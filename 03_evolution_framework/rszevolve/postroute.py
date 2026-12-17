"""Post-route (sign-off) validation: run the complete OpenROAD-flow-scripts flow with the stock binary and with a
champion binary, identical in every other respect, and compare final QoR.

    make postroute CHAMPION=33 POSTROUTE_DESIGNS="nangate45/gcd asap7/gcd" POSTROUTE_JOBS=8

Flow: synthesis -> floorplan -> placement (incl. repair_design/repair_timing) -> CTS (+repair_timing) -> global
route (+repair_timing) -> detailed route -> parasitic extraction -> final report. The champion's resizer is used at
every repair_timing call of the flow; everything else is identical OpenROAD code.

Output: 16_postroute/<variant>/<design>/<stock|champion_NNNN>/{metrics.json,make.log} and 16_postroute/REPORT.md.
Scales with POSTROUTE_JOBS (designs x {stock, champion} in parallel); each job gets cores/POSTROUTE_JOBS threads.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from .config import PATHS, Knobs
from .eval.checkpoints import orfs_env, orfs_flow_dir, orfs_var
from .util import log, now_iso, read_json, run, write_json, write_text

OUT = PATHS.root / "16_postroute"

# ORFS final-stage metric keys (prefix "finish__"); several spellings exist across ORFS versions.
METRIC_KEYS = {
    "wns": [r"^finish__timing__setup__ws$", r"^finish__timing__wns$"],
    "tns": [r"^finish__timing__setup__tns$", r"^finish__timing__tns$"],
    "fep": [r"^finish__timing__drv__setup_violation_count$"],
    "hold_ws": [r"^finish__timing__hold__ws$"],
    "area": [r"^finish__design__instance__area$"],
    "power": [r"^finish__power__total$"],
    "drc": [r"^detailedroute__route__drc_errors$", r"^finish__route__drc_errors$"],
    "wirelength": [r"^detailedroute__route__wirelength$"],
}


def _binary_nospace(kind: str) -> Path:
    src = PATHS.openroad_stock if kind == "stock" else PATHS.build / "bin" / f"openroad_{kind}"
    if not src.exists():
        raise SystemExit(f"{src} missing (for a champion run `make test-champion` once to save its binary)")
    dst = PATHS.workdir / "bin" / f"openroad_{kind}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists() or dst.stat().st_size != src.stat().st_size or dst.stat().st_mtime < src.stat().st_mtime:
        if dst.exists():
            dst.chmod(0o755); dst.unlink()
        shutil.copy2(src, dst)
    return dst


def _collect_metrics(work: Path) -> dict[str, Any]:
    flat: dict[str, Any] = {}
    for f in sorted(work.rglob("logs/**/*.json")):
        try:
            d = json.loads(f.read_text())
        except Exception:
            continue
        if isinstance(d, dict):
            for k, v in d.items():
                if isinstance(v, (int, float)):
                    flat[k] = v
    out: dict[str, Any] = {}
    for name, pats in METRIC_KEYS.items():
        for pat in pats:
            hit = [k for k in flat if re.match(pat, k)]
            if hit:
                out[name] = flat[hit[0]]; break
    out["_all_finish_keys"] = {k: v for k, v in flat.items() if k.startswith("finish__")}
    return out


def run_flow(design_key: str, kind: str, variant: str, threads: int, timeout: int) -> dict[str, Any]:
    pdk, name = design_key.split("/")
    flow = orfs_flow_dir()
    cfg = flow / "designs" / pdk / name / "config.mk"
    work = PATHS.workdir / "postroute" / variant / f"{pdk}__{name}" / kind
    out = OUT / variant / f"{pdk}__{name}" / kind
    out.mkdir(parents=True, exist_ok=True)
    cached = read_json(out / "metrics.json", {}) or {}
    if cached.get("ok"):
        return cached
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    cmd = [PATHS.gmake, "-f", flow / "Makefile", f"FLOW_HOME={flow}", f"DESIGN_CONFIG={cfg}", f"WORK_HOME={work}",
           f"OPENROAD_EXE={_binary_nospace(kind)}", f"YOSYS_EXE={PATHS.yosys}", f"NUM_CORES={threads}"]
    if variant == "stressed":
        sdc = PATHS.designs / pdk / name / "stressed.sdc"
        if not sdc.exists():
            raise SystemExit(f"{sdc} missing (make checkpoints / study-prepare)")
        stable = work / "stressed.sdc"; shutil.copy2(sdc, stable)
        cmd.append(f"SDC_FILE={stable}")
    # Stop at the final report (routing, extraction, sign-off timing); skip GDS merge (needs KLayout, no timing impact).
    nick = orfs_var(design_key, "DESIGN_NICKNAME") or name
    cmd.append(str(work / "results" / pdk / nick / "base" / "6_final.odb"))
    env = orfs_env(flow) | {"NUM_CORES": str(threads)}
    t0 = time.time()
    log(f"postroute {design_key} [{kind}, {variant}]: full ORFS flow ({threads} threads)")
    r = run(cmd, cwd=flow, env=env, timeout=timeout, log_file=out / "make.log")
    m = _collect_metrics(work)
    res = {"design": design_key, "kind": kind, "variant": variant, "ok": r.ok and "wns" in m, "seconds": round(time.time() - t0),
           "returncode": r.returncode, "timed_out": r.timed_out, **m, "when": now_iso()}
    write_json(out / "metrics.json", res)
    log(f"postroute {design_key} [{kind}]: {'ok' if res['ok'] else 'FAILED'} in {res['seconds']}s  WNS {m.get('wns')} TNS {m.get('tns')} FEP {m.get('fep')}")
    return res


def _pct(new: float | None, ref: float | None, lower_is_better: bool = False) -> str:
    if new is None or ref is None:
        return "n/a"
    if lower_is_better:   # area, power, fep, drc: positive % = reduction
        return "n/a" if ref == 0 else f"{100.0 * (ref - new) / abs(ref):+.1f}%"
    if ref >= 0:
        return "met" if new >= 0 else f"{new:+.4g}"
    return f"{100.0 * (new - ref) / abs(ref):+.1f}%"


def report(champion: int, variant: str, designs: list[str]) -> Path:
    kind = f"champion_{champion:04d}"
    lines = [f"# Post-route (sign-off) validation: champion {champion} vs stock OpenROAD ({variant} constraints)", "",
             f"Full ORFS flow (synthesis to detailed route + extraction), identical except the resizer. Generated {now_iso()}.",
             "Positive % = champion better (for area/power/FEP/DRC: positive = reduction).", "",
             "| design | WNS stock -> champ | WNS | TNS | violating endpoints | area | power | DRC errors stock/champ |",
             "|---|---|---|---|---|---|---|---|"]
    for d in designs:
        pdk, name = d.split("/")
        s = read_json(OUT / variant / f"{pdk}__{name}" / "stock" / "metrics.json", {}) or {}
        c = read_json(OUT / variant / f"{pdk}__{name}" / kind / "metrics.json", {}) or {}
        if not (s.get("ok") and c.get("ok")):
            lines.append(f"| {d} | incomplete (stock ok={s.get('ok')}, champion ok={c.get('ok')}) | | | | | | |"); continue
        lines.append(f"| {d} | {s['wns']:+.4g} -> {c['wns']:+.4g} | {_pct(c['wns'], s['wns'])} | {_pct(c.get('tns'), s.get('tns'))} | "
                     f"{s.get('fep')} -> {c.get('fep')} ({_pct(c.get('fep'), s.get('fep'), True)}) | {_pct(c.get('area'), s.get('area'), True)} | "
                     f"{_pct(c.get('power'), s.get('power'), True)} | {s.get('drc')}/{c.get('drc')} |")
    p = OUT / f"REPORT_{variant}_{kind}.md"
    write_text(p, "\n".join(lines) + "\n")
    log(f"postroute report: {p}")
    return p


# Rough relative runtime of a full flow, used only to start the longest flows first (longest-processing-time order).
_SIZE_HINT = {"jpeg": 9, "ethmac": 9, "tinyRocket": 8, "ibex": 7, "riscv32i": 5, "dynamic_node": 5, "aes": 4, "gcd": 1}


def main(champion: int, designs: list[str], variant: str | list[str] = "nominal", jobs: int = 2, timeout: int = 6 * 3600,
         threads: int | None = None) -> int:
    """Run stock + champion full flows for every design and variant on one shared worker pool.
    threads: NUM_CORES per flow (default cores/jobs). Most flow phases are single-threaded, so oversubscribing
    (jobs * threads > cores) keeps the machine busy."""
    kind = f"champion_{champion:04d}"
    variants = [variant] if isinstance(variant, str) else list(variant)
    orfs_env(orfs_flow_dir())        # create the shared helper venv once, before parallel jobs race on it
    for k in ("stock", kind):
        _binary_nospace(k)
    cores = os.cpu_count() or 4
    threads = threads or max(1, cores // max(1, jobs))
    work = [(d, k, v) for v in variants for d in designs for k in ("stock", kind)]
    work.sort(key=lambda w: -_SIZE_HINT.get(w[0].split("/")[1], 3))
    log(f"postroute: {len(work)} full flows, {jobs} in parallel x {threads} threads ({cores} cores)")
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        list(ex.map(lambda w: run_flow(w[0], w[1], w[2], threads, timeout), work))
    for v in variants:
        report(champion, v, designs)
    return 0
