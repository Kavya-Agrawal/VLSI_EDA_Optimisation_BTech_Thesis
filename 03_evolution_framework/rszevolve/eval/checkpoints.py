"""Produce placed checkpoints with ORFS (synth -> floorplan -> global place -> repair_design -> detailed
place, *without* repair_timing) and calibrate a `stressed.sdc` so the stock resizer is left with real
negative slack to repair.

    make checkpoints TIER=A      ->  04_benchmarks/designs/<pdk>/<design>/{placed.odb,nominal.sdc,stressed.sdc,design.json}

ORFS is driven exactly as a user would: `make -C flow DESIGN_CONFIG=... place` with
ENABLE_PLACE_REPAIR_TIMING=0, OPENROAD_EXE/YOSYS_EXE pointing at our binaries and WORK_HOME under
04_benchmarks/orfs_runs/ so nothing is written into the submodule."""
from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

from ..config import PATHS, Knobs, designs_for_tier
from ..util import log, now_iso, read_json, run, write_json, write_text
from .run_eval import Design, run_one

STRESS_RATIOS = [2.00, 1.60, 1.30, 1.15, 1.00, 0.90, 0.80, 0.70, 0.60, 0.50]


def orfs_env(flow_dir: Path) -> dict[str, str]:
    """PATH for ORFS: framework venv first (pyyaml etc.), GNU coreutils (GNU realpath), Homebrew, then the rest."""
    import os, subprocess
    venv = PATHS.workdir / "venv"
    if not (venv / "bin" / "python").exists():
        venv.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([PATHS_PY(), "-m", "venv", str(venv)], check=True)
        subprocess.run([str(venv / "bin" / "pip"), "install", "-q", "pyyaml"], check=True)
    parts = [str(venv / "bin"), "/opt/homebrew/opt/coreutils/libexec/gnubin",
             "/opt/homebrew/opt/make/libexec/gnubin", "/opt/homebrew/bin", "/usr/local/bin", os.environ.get("PATH", "")]
    return {"PATH": ":".join(p for p in parts if p), "PWD": str(flow_dir), "PYTHON_EXE": str(venv / "bin" / "python")}


def PATHS_PY() -> str:
    import os, shutil
    for c in (os.environ.get("PYTHON"), "python3.12", "python3.13", "python3.11", "python3"):
        if c and shutil.which(c):
            return c
    return "python3"


def orfs_flow_dir() -> Path:
    """ORFS flow dir usable by make/bash: the submodule itself, or (repo path has spaces) a git worktree of the
    pinned commit under PATHS.workdir/orfs sharing the submodule's objects."""
    flow = PATHS.orfs_src / "flow"
    if " " not in str(PATHS.orfs_src):
        return flow
    wt = PATHS.workdir / "orfs"
    sha = run(["git", "-C", PATHS.orfs_src, "rev-parse", "HEAD"], timeout=60).stdout.strip()
    if not (wt / "flow" / "Makefile").exists():
        wt.parent.mkdir(parents=True, exist_ok=True)
        log(f"ORFS: creating space-free worktree at {wt} @ {sha[:12]}")
        r = run(["git", "-C", PATHS.orfs_src, "worktree", "add", "--detach", wt, sha], timeout=1800)
        if not r.ok:
            raise RuntimeError("git worktree add failed: " + r.stdout[-800:])
    else:
        cur = run(["git", "-C", wt, "rev-parse", "HEAD"], timeout=60).stdout.strip()
        if cur != sha:
            run(["git", "-C", wt, "checkout", "--detach", sha], timeout=600)
    return wt / "flow"


def stock_binary_nospace() -> Path:
    """ORFS realpath()s OPENROAD_EXE; keep a copy of the stock binary at a space-free path."""
    src = PATHS.openroad_stock
    if " " not in str(src):
        return src
    dst = PATHS.workdir / "bin" / "openroad_stock"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime or dst.stat().st_size != src.stat().st_size:
        shutil.copy2(src, dst)
    return dst


def orfs_make(design_key: str, target: str, *, extra: dict[str, str] | None = None, timeout: int = 7200,
              work_tag: str = "orfs_runs") -> tuple[Path, Path, "RunResult"]:
    pdk, name = design_key.split("/")
    flow = orfs_flow_dir()
    cfg = flow / "designs" / pdk / name / "config.mk"
    if not cfg.exists():
        raise FileNotFoundError(f"no ORFS design config at {cfg}")
    work = PATHS.workdir / work_tag / f"{pdk}__{name}"
    work.mkdir(parents=True, exist_ok=True)
    cmd = [PATHS.gmake, "-f", flow / "Makefile", f"FLOW_HOME={flow}", f"DESIGN_CONFIG={cfg}", f"WORK_HOME={work}",
           f"OPENROAD_EXE={stock_binary_nospace()}", f"YOSYS_EXE={PATHS.yosys}", "ENABLE_PLACE_REPAIR_TIMING=0"]
    for k, v in (extra or {}).items():
        cmd.append(f"{k}={v}")
    cmd.append(target)
    log(f"ORFS {design_key}: make {target} (work={work})")
    log_name = f"make_{Path(str(target)).name}.log"
    res = run(cmd, cwd=flow, env=orfs_env(flow), timeout=timeout, log_file=work / log_name)
    # keep the make log next to the repo's benchmark folder too
    mirror = PATHS.orfs_runs / (f"{pdk}__{name}" if work_tag == "orfs_runs" else f"{work_tag}__{pdk}__{name}")
    mirror.mkdir(parents=True, exist_ok=True)
    shutil.copy2(work / log_name, mirror / log_name)
    return work, cfg, res


def orfs_var(design_key: str, var: str) -> str:
    """Ask the ORFS Makefile for a resolved variable (print-% target)."""
    pdk, name = design_key.split("/")
    flow = orfs_flow_dir()
    cfg = flow / "designs" / pdk / name / "config.mk"
    res = run([PATHS.gmake, "-s", "-f", flow / "Makefile", f"FLOW_HOME={flow}", f"DESIGN_CONFIG={cfg}", f"print-{var}"],
              cwd=flow, env=orfs_env(flow), timeout=120)
    for line in res.stdout.splitlines():
        for pre in (f"{var}: ", f"{var} = "):
            if line.startswith(pre):
                return line[len(pre):].strip()
    return ""


def results_dir(work: Path, design_key: str) -> Path:
    pdk, name = design_key.split("/")
    nick = orfs_var(design_key, "DESIGN_NICKNAME") or name
    return work / "results" / pdk / nick / "base"


def scale_sdc(src: Path, dst: Path, ratio: float) -> float:
    """Copy an SDC scaling every create_clock -period by `ratio`. Returns the (largest) new period."""
    text = src.read_text()
    periods: list[float] = []

    def repl(m: re.Match) -> str:
        p = float(m.group(2)) * ratio
        periods.append(p)
        return f"{m.group(1)}{p:.6g}"
    out = re.sub(r"(create_clock[^\n]*?-period\s+)([0-9.eE+-]+)", repl, text)
    # ORFS constraint.sdc style: set clk_period X
    out = re.sub(r"(set\s+clk_period\s+)([0-9.eE+-]+)", lambda m: (periods.append(float(m.group(2)) * ratio) or f"{m.group(1)}{float(m.group(2))*ratio:.6g}"), out)
    write_text(dst, f"# derived from {src.name} with clock periods scaled by {ratio}\n" + out)
    return max(periods) if periods else 0.0


def sdc_period(p: Path) -> float:
    text = p.read_text()
    vals = [float(x) for x in re.findall(r"create_clock[^\n]*?-period\s+([0-9.eE+-]+)", text)]
    vals += [float(x) for x in re.findall(r"set\s+clk_period\s+([0-9.eE+-]+)", text)]
    return max(vals) if vals else 0.0


def make_checkpoint(design_key: str, knobs: Knobs, *, force: bool = False, calibrate: bool = True) -> dict[str, Any]:
    pdk, name = design_key.split("/")
    ddir = PATHS.designs / pdk / name
    meta_path = ddir / "design.json"
    if meta_path.exists() and (ddir / "placed.odb").exists() and not force:
        log(f"{design_key}: checkpoint exists (use --force to regenerate)")
        return read_json(meta_path)
    work, cfg, res = orfs_make(design_key, "place", timeout=knobs.build_timeout_s)
    rdir = results_dir(work, design_key)
    odb, sdc = rdir / "3_5_place_dp.odb", rdir / "3_place.sdc"
    if not res.ok or not odb.exists():
        raise RuntimeError(f"ORFS place failed for {design_key}; see {work}/make_place.log (rc={res.returncode})")
    ddir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(odb, ddir / "placed.odb")
    shutil.copy2(sdc, ddir / "nominal.sdc")
    libs = orfs_var(design_key, "LIB_FILES").split()
    platform_dir = orfs_var(design_key, "PLATFORM_DIR")
    set_rc = orfs_var(design_key, "LAYER_PARASITICS_FILE") or f"{platform_dir}/setRC.tcl"
    meta = {
        "pdk": pdk, "design": name, "top": orfs_var(design_key, "DESIGN_NAME"),
        "odb": "placed.odb", "sdc": {"nominal": "nominal.sdc"},
        "libs": libs, "set_rc": set_rc, "dont_use": orfs_var(design_key, "DONT_USE_CELLS"),
        "clock_period_ns": {"nominal": sdc_period(ddir / "nominal.sdc")},
        "provenance": {"orfs_config": str(cfg), "orfs_results": str(rdir), "generated": now_iso(),
                       "openroad": str(PATHS.openroad_stock), "stage": "3_5_place_dp (ENABLE_PLACE_REPAIR_TIMING=0)",
                       "instances": None},
    }
    write_json(meta_path, meta)
    log(f"{design_key}: checkpoint written ({(ddir/'placed.odb').stat().st_size/1e6:.1f} MB), nominal period {meta['clock_period_ns']['nominal']}")
    if calibrate:
        calibrate_stress(design_key, knobs)
    return read_json(meta_path)


# Box checkpoints: ORFS stage outputs taken right before the Resizer call a box evolves. All stages run in one work
# dir per design (orfs_runs_cts), so a later stage reuses the earlier ones (3_3_place_gp is an intermediate of 4_1_cts).
STAGES: dict[str, dict[str, Any]] = {
    # after clock-tree synthesis, before the CTS-stage repair_timing (setup then hold)
    "cts": {"result": "4_1_cts.odb", "extra": {"SKIP_CTS_REPAIR_TIMING": "1"},
            "doc": "4_1_cts (SKIP_CTS_REPAIR_TIMING=1): clock tree built, no repair_timing yet"},
    # after (timing-driven) global placement, before resize.tcl's repair_design
    "gp": {"result": "3_3_place_gp.odb", "extra": {"SKIP_CTS_REPAIR_TIMING": "1"},
           "doc": "3_3_place_gp: global placement done, before repair_design (not yet legalized)"},
}


def make_stage_checkpoint(design_key: str, stage: str, knobs: Knobs, *, force: bool = False) -> dict[str, Any]:
    """Store the ORFS output of `stage` as <stage>.odb next to the design's other checkpoints; design.json gets
    "odb_<stage>". Uses the design's existing design.json / calibrated SDCs (same SDC variants everywhere)."""
    spec = STAGES[stage]
    pdk, name = design_key.split("/")
    ddir = PATHS.designs / pdk / name
    meta_path = ddir / "design.json"
    meta = read_json(meta_path)
    if not meta:
        raise FileNotFoundError(f"{meta_path} missing: run the placed checkpoint first (make checkpoints)")
    if (ddir / f"{stage}.odb").exists() and meta.get(f"odb_{stage}") and not force:
        log(f"{design_key}: {stage} checkpoint exists (use --force to regenerate)")
        return meta
    nick = orfs_var(design_key, "DESIGN_NICKNAME") or name
    target = PATHS.workdir / "orfs_runs_cts" / f"{pdk}__{name}" / "results" / pdk / nick / "base" / spec["result"]
    if not target.exists() or force:
        work, cfg, res = orfs_make(design_key, str(target), extra=spec["extra"], timeout=knobs.build_timeout_s,
                                   work_tag="orfs_runs_cts")
        if not res.ok or not target.exists():
            raise RuntimeError(f"ORFS {stage} failed for {design_key}; see {work} (rc={res.returncode})")
    shutil.copy2(target, ddir / f"{stage}.odb")
    meta = read_json(meta_path)          # re-read: other processes may have updated it meanwhile
    meta[f"odb_{stage}"] = f"{stage}.odb"
    meta.setdefault("provenance", {})[stage] = {"stage": spec["doc"], "orfs_results": str(target.parent),
                                                "openroad": str(PATHS.openroad_stock), "generated": now_iso()}
    write_json(meta_path, meta)
    log(f"{design_key}: {stage} checkpoint written ({(ddir / f'{stage}.odb').stat().st_size/1e6:.1f} MB)")
    return meta


def make_cts_checkpoint(design_key: str, knobs: Knobs, *, force: bool = False) -> dict[str, Any]:
    return make_stage_checkpoint(design_key, "cts", knobs, force=force)


def make_stage_tier(keys: list[str], stage: str, knobs: Knobs, *, force: bool = False,
                    jobs: int = 1) -> tuple[list[str], list[tuple[str, str]]]:
    from concurrent.futures import ThreadPoolExecutor
    done, failed = [], []
    def one(k: str):
        try:
            make_stage_checkpoint(k, stage, knobs, force=force); return k, None
        except Exception as e:   # keep going; report at the end
            log(f"{k}: {stage} checkpoint FAILED: {e}"); return k, str(e)
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        for k, err in ex.map(one, keys):
            (failed.append((k, err)) if err else done.append(k))
    log(f"{stage} checkpoints done: {done}; failed: {failed}")
    return done, failed


def make_cts_tier(keys: list[str], knobs: Knobs, *, force: bool = False, jobs: int = 1):
    return make_stage_tier(keys, "cts", knobs, force=force, jobs=jobs)


def calibrate_stress(design_key: str, knobs: Knobs) -> dict[str, Any]:
    """Find the largest clock-period scale factor whose stock post-repair WNS is at most
    knobs.stressed_wns_target_ratio * period (i.e. clearly negative), and write stressed.sdc."""
    pdk, name = design_key.split("/")
    ddir = PATHS.designs / pdk / name
    meta = read_json(ddir / "design.json")
    d = Design(design_key, ddir, meta)
    cal_dir = ddir / "calibration"
    table: list[dict[str, Any]] = []
    target = knobs.stressed_wns_target_ratio            # e.g. -0.08: stock repair leaves WNS ~ -8% of the period
    for ratio in STRESS_RATIOS:                          # loosest first; stop once we pass the target
        tmp = cal_dir / f"stress_{ratio:.2f}.sdc"
        period = scale_sdc(ddir / "nominal.sdc", tmp, ratio)
        r = run_one(PATHS.openroad_stock, d, "nominal", cal_dir / f"r{ratio:.2f}", knobs, sdc_override=tmp)
        if not r.ok:
            table.append({"ratio": ratio, "period": period, "ok": False, "error": r.error}); continue
        wns_post, tns_post = float(r.post["wns_setup"]), float(r.post["tns_setup"])
        row = {"ratio": ratio, "period": period, "ok": True, "wns_pre": float(r.pre["wns_setup"]), "wns_post": wns_post,
               "tns_post": tns_post, "wns_post_pct_period": 100.0 * wns_post / period if period else 0.0}
        table.append(row)
        log(f"{design_key}: ratio {ratio:.2f} period {period:.4g}: WNS {row['wns_pre']:+.4f} -> {wns_post:+.4f} ({row['wns_post_pct_period']:+.1f}% of period)")
        if period and wns_post / period <= target:
            break
    ok_rows = [t for t in table if t.get("ok") and t["period"]]
    # closest to the target fraction, preferring rows that are actually negative
    neg = [t for t in ok_rows if t["wns_post"] < 0]
    pool = neg or ok_rows
    chosen = min(pool, key=lambda t: abs(t["wns_post"] / t["period"] - target)) if pool else None
    if chosen is None:
        raise RuntimeError(f"{design_key}: could not calibrate a stressed SDC; see {cal_dir}")
    scale_sdc(ddir / "nominal.sdc", ddir / "stressed.sdc", chosen["ratio"])
    meta["sdc"]["stressed"] = "stressed.sdc"
    meta["clock_period_ns"]["stressed"] = chosen["period"]
    meta["stress_calibration"] = {"chosen_ratio": chosen["ratio"], "target_wns_ratio": knobs.stressed_wns_target_ratio,
                                  "table": table, "binary": str(PATHS.openroad_stock), "when": now_iso()}
    write_json(ddir / "design.json", meta)
    log(f"{design_key}: stressed.sdc = nominal x {chosen['ratio']:.2f} (period {chosen['period']:.4g}, stock post-repair WNS {chosen['wns_post']:+.4f})")
    return meta


def make_tier(tier: str, knobs: Knobs, *, only: list[str] | None = None, force: bool = False, calibrate: bool = True) -> None:
    keys = only or designs_for_tier(tier)
    done, failed = [], []
    for k in keys:
        try:
            make_checkpoint(k, knobs, force=force, calibrate=calibrate)
            done.append(k)
        except Exception as e:  # keep going; report at the end
            log(f"{k}: FAILED: {e}")
            failed.append((k, str(e)))
    log(f"checkpoints done: {done}; failed: {failed}")
    index = {"generated": now_iso(), "designs": {}}
    for p in sorted(PATHS.designs.glob("*/*/design.json")):
        m = read_json(p)
        index["designs"][f"{m['pdk']}/{m['design']}"] = {"periods": m.get("clock_period_ns"), "ready": (p.parent / "placed.odb").exists()}
    write_json(PATHS.benchmarks / "INDEX.json", index)
    if failed:
        raise SystemExit(1)
