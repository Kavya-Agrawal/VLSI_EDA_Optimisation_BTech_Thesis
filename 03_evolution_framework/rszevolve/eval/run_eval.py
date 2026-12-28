"""Run eval_repair_timing.tcl for a set of designs with a given openroad binary and collect results.

A design lives in 04_benchmarks/designs/<pdk>/<design>/ with a design.json:
{
  "pdk": "nangate45", "design": "gcd", "top": "gcd",
  "odb": "placed.odb",                       # relative to the design dir
  "sdc": {"nominal": "nominal.sdc", "stressed": "stressed.sdc"},
  "libs": ["/abs/path/NangateOpenCellLibrary_typical.lib"],
  "set_rc": "/abs/path/setRC.tcl",
  "dont_use": "TAPCELL_X1 FILLCELL_X1 AOI211_X1 OAI211_X1",
  "clock_period_ns": {"nominal": 0.25, "stressed": 0.19},
  "provenance": {...}
}
Results for one (design, variant, replicate) are a directory with metrics.json, paths_pre.json,
paths_post.json, openroad.log and or_metrics.json."""
from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..config import PATHS, Knobs
from ..util import log, read_json, run, write_json


@dataclass
class Design:
    key: str                 # "nangate45/gcd"
    dir: Path
    meta: dict[str, Any]

    @property
    def odb(self) -> Path:
        return self.dir / self.meta["odb"]

    def odb_for(self, checkpoint: str = "placed") -> Path:
        """"placed" = 3_5_place_dp checkpoint (design.json "odb"); "cts" = post-CTS, pre-repair ("odb_cts")."""
        if checkpoint == "placed":
            return self.odb
        return self.dir / self.meta.get(f"odb_{checkpoint}", f"{checkpoint}.odb")

    def sdc(self, variant: str) -> Path:
        return self.dir / self.meta["sdc"][variant]

    def _resolve(self, p: str) -> str:
        """design.json may hold absolute platform paths from another machine (checkpoints made on the Mac, run on a
        server): when such a path does not exist here, rebase it onto this machine's ORFS flow/platforms."""
        q = Path(p) if Path(p).is_absolute() else self.dir / p
        if q.exists() or "/flow/platforms/" not in str(q):
            return str(q)
        local = PATHS.orfs_src / "flow" / "platforms" / str(q).split("/flow/platforms/", 1)[1]
        return str(local) if local.exists() else str(q)

    @property
    def libs(self) -> list[str]:
        return [self._resolve(p) for p in self.meta["libs"]]

    @property
    def set_rc(self) -> str:
        return self._resolve(self.meta["set_rc"])

    def period(self, variant: str) -> float:
        return float(self.meta["clock_period_ns"][variant])

    def ready(self, variant: str, checkpoint: str = "placed") -> bool:
        return self.odb_for(checkpoint).exists() and self.sdc(variant).exists()


COUNTER_RE = __import__("re").compile(r"RSZ_EVOLVE\s+([A-Za-z0-9_.:-]+)\s+fired=(\d+)")
STAT_RES = {
    "buffers_removed": r"RSZ-0059\] Removed (\d+) buffers",
    "buffers_inserted": r"RSZ-0045\] Inserted (\d+) buffers",
    "resized": r"RSZ-0051\] Resized (\d+) instances",
    "pins_swapped": r"RSZ-0043\] Swapped pins on (\d+) instances",
    "cloned": r"RSZ-0049\] Cloned (\d+) instances",
    "hold_endpoints_found": r"RSZ-0046\] Found (\d+) endpoints with hold violations",
    "hold_buffers_inserted": r"RSZ-0032\] Inserted (\d+) hold buffers",
    "hold_resized": r"RSZ-0132\] Resized (\d+) instances",
    "drv_buffers_inserted": r"RSZ-0048\] Inserted (\d+) buffers in \d+ nets",
    "drv_long_wires": r"RSZ-0047\] Found (\d+) long wires",
}


def parse_counters(log_text: str) -> dict[str, int]:
    """Sum `RSZ_EVOLVE <name> fired=<n>` lines that candidate code prints, so we can tell
    'new logic never ran' apart from 'new logic ran and was neutral'."""
    out: dict[str, int] = {}
    for name, n in COUNTER_RE.findall(log_text):
        out[name] = out.get(name, 0) + int(n)
    return out


def parse_repair_stats(log_text: str) -> dict[str, int]:
    import re
    out: dict[str, int] = {}
    for key, rx in STAT_RES.items():
        m = re.findall(rx, log_text)
        if m:
            out[key] = int(m[-1])
    return out


def load_design(key: str) -> Design:
    d = PATHS.designs / key
    meta = read_json(d / "design.json")
    if not meta:
        raise FileNotFoundError(f"{d/'design.json'} missing: run `make checkpoints`")
    return Design(key, d, meta)


def env_for(design: Design, variant: str, out_dir: Path, knobs: Knobs, *, skip_repair: bool = False,
            repair_args: str | None = None, sdc_override: Path | None = None) -> dict[str, str]:
    args = repair_args or knobs.repair_timing_args
    if knobs.hold_margin_period_frac > 0 and "-hold" in args.split() and "-hold_margin" not in args:
        args += f" -hold_margin {knobs.hold_margin_period_frac * design.period(variant):.6g}"
    return {
        "EVO_LIBS": ";".join(design.libs),
        "EVO_ODB": str(design.odb_for(knobs.checkpoint)),
        "EVO_SDC": str(sdc_override or design.sdc(variant)),
        "EVO_SET_RC": design.set_rc,
        "EVO_OUT_DIR": str(out_dir),
        "EVO_REPAIR_ARGS": args,
        "EVO_PATH_COUNT": str(knobs.path_count),
        "EVO_DONT_USE": design.meta.get("dont_use", ""),
        "EVO_SKIP_REPAIR": "1" if skip_repair else "0",
        "EVO_WRITE_LEC": "1" if knobs.lec_enabled else "0",
        "EVO_PRE_REPAIR_ARGS": knobs.pre_repair_args,
        "EVO_PROPAGATED_CLOCK": "1" if knobs.propagated_clock else "0",
        "EVO_REPAIR_CMD": knobs.repair_cmd,
        "EVO_FINAL_REPAIR_ARGS": knobs.final_repair_args,
    }


@dataclass
class EvalRun:
    design: str
    variant: str
    replicate: int
    out_dir: Path
    ok: bool
    seconds: float
    metrics: dict[str, Any] = field(default_factory=dict)
    error: str = ""

    @property
    def post(self) -> dict[str, Any]:
        return self.metrics.get("post", {})

    @property
    def pre(self) -> dict[str, Any]:
        return self.metrics.get("pre", {})

    @property
    def mid(self) -> dict[str, Any]:
        return self.metrics.get("mid", {})

    @property
    def final(self) -> dict[str, Any]:
        return self.metrics.get("final", {})


def run_one(binary: Path, design: Design, variant: str, out_dir: Path, knobs: Knobs, *, replicate: int = 0,
            skip_repair: bool = False, repair_args: str | None = None, sdc_override: Path | None = None,
            timeout: int | None = None) -> EvalRun:
    out_dir.mkdir(parents=True, exist_ok=True)
    env = env_for(design, variant, out_dir, knobs, skip_repair=skip_repair, repair_args=repair_args, sdc_override=sdc_override)
    cmd = [binary, "-no_splash", "-exit", "-metrics", out_dir / "or_metrics.json", PATHS.tcl / knobs.eval_script]
    # CPU time (user + sys) of the whole OpenROAD run: a load-independent runtime measure (wall time swings with the
    # number of parallel jobs). GNU time is Linux-only; on macOS no CPU time is recorded and the runtime gate is skipped.
    import sys as _sys
    if _sys.platform.startswith("linux") and Path("/usr/bin/time").exists():
        cmd = ["/usr/bin/time", "-f", "EVO_CPU_S %U %S", *cmd]
    res = run(cmd, env=env, timeout=timeout or knobs.eval_timeout_s, log_file=out_dir / "openroad.log")
    metrics = read_json(out_dir / "metrics.json", {}) or {}
    if metrics:
        import re as _re
        cpu = _re.findall(r"EVO_CPU_S ([0-9.]+) ([0-9.]+)", res.stdout)
        if cpu:
            metrics["cpu_s"] = float(cpu[-1][0]) + float(cpu[-1][1])
        metrics["evolve_counters"] = parse_counters(res.stdout)
        metrics["repair_stats"] = parse_repair_stats(res.stdout)
        write_json(out_dir / "metrics.json", metrics)
    ok = res.ok and bool(metrics.get("post"))
    err = ""
    if not ok:
        tail_lines = [l for l in res.stdout.splitlines() if "ERROR" in l or "Error" in l or "error" in l][-5:]
        err = ("timeout" if res.timed_out else f"rc={res.returncode}") + (": " + " | ".join(tail_lines) if tail_lines else "")
    er = EvalRun(design.key, variant, replicate, out_dir, ok, res.seconds, metrics, err)
    write_json(out_dir / "run.json", {"design": design.key, "variant": variant, "replicate": replicate, "ok": ok,
                                      "seconds": round(res.seconds, 2), "error": err, "binary": str(binary),
                                      "repair_args": env["EVO_REPAIR_ARGS"]})
    status = f"WNS {metrics.get('pre',{}).get('wns_setup','?')} -> {metrics.get('post',{}).get('wns_setup','?')}  TNS {metrics.get('pre',{}).get('tns_setup','?')} -> {metrics.get('post',{}).get('tns_setup','?')}" if ok else err
    log(f"eval {design.key}/{variant} r{replicate}: {'ok' if ok else 'FAIL'} in {res.seconds:.0f}s  {status}")
    return er


def run_suite(binary: Path, design_keys: list[str], variant: str, out_root: Path, knobs: Knobs, *,
              replicates: int = 1, **kw) -> list[EvalRun]:
    jobs = []
    for key in design_keys:
        try:
            d = load_design(key)
        except FileNotFoundError as e:
            log(f"skip {key}: {e}")
            continue
        if not d.ready(variant, knobs.checkpoint):
            log(f"skip {key}/{variant}: {knobs.checkpoint} checkpoint or sdc missing")
            continue
        for r in range(replicates):
            jobs.append((d, r))
    # Designs are independent OpenROAD processes (mostly single-threaded), so run them in parallel.
    # Results are identical to sequential runs; only wall time changes. EVAL_JOBS=1 restores sequential.
    import os
    from concurrent.futures import ThreadPoolExecutor
    workers = max(1, min(len(jobs), int(os.environ.get("EVAL_JOBS", "4"))))
    def _one(job):
        d, r = job
        return run_one(binary, d, variant, out_root / d.key.replace("/", "__") / f"{variant}_r{r}", knobs, replicate=r, **kw)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        runs: list[EvalRun] = list(ex.map(_one, jobs))
    write_json(out_root / "runs.json", [{k: (str(v) if isinstance(v, Path) else v) for k, v in vars(x).items() if k != "metrics"} | {"post": x.post, "pre": x.pre} for x in runs])
    return runs


def aggregate(runs: list[EvalRun]) -> dict[str, dict[str, Any]]:
    """Per design: mean/min/max over replicates of the key post-repair numbers, plus determinism flag."""
    by: dict[str, list[EvalRun]] = {}
    for r in runs:
        by.setdefault(r.design, []).append(r)
    out: dict[str, dict[str, Any]] = {}
    for key, rs in by.items():
        good = [r for r in rs if r.ok]
        if not good:
            out[key] = {"ok": False, "error": "; ".join(sorted({r.error for r in rs}))}
            continue
        def stat(field: str, src: str = "post") -> dict[str, float]:
            vals = [float(getattr(r, src).get(field, 0.0)) for r in good]
            return {"mean": sum(vals) / len(vals), "min": min(vals), "max": max(vals)}
        wns = stat("wns_setup"); tns = stat("tns_setup")
        out[key] = {
            "ok": True, "replicates": len(good), "failed": len(rs) - len(good),
            "period_ns": float(good[0].metrics.get("clock_period_ns", 0)),
            "endpoints": int(good[0].metrics.get("endpoints", 0)),
            "pre": {"wns_setup": good[0].pre.get("wns_setup"), "tns_setup": good[0].pre.get("tns_setup"),
                    "setup_violations": good[0].pre.get("setup_violations"), "area_um2": good[0].pre.get("area_um2"),
                    "drv": sum(float(good[0].pre.get(k, 0) or 0) for k in ("drv_slew", "drv_cap", "drv_fanout")),
                    "wns_hold": good[0].pre.get("wns_hold"), "hold_violations": good[0].pre.get("hold_violations")},
            "post": {
                "wns_setup": wns, "tns_setup": tns,
                "wns_hold": stat("wns_hold"), "tns_hold": stat("tns_hold"),
                "setup_violations": stat("setup_violations"), "hold_violations": stat("hold_violations"),
                "area_um2": stat("area_um2"), "util": stat("util"), "instances": stat("instances"), "buffers": stat("buffers"),
                "drv": stat("drv_slew")["mean"] + stat("drv_cap")["mean"] + stat("drv_fanout")["mean"],
                "placement_violations": max(float(r.metrics.get("placement_violations", 0) or 0) for r in good),
            },
            # only present when the harness runs a measured pre-repair (EVO_PRE_REPAIR_ARGS), e.g. the HOLD box
            "mid": ({"wns_setup": stat("wns_setup", "mid"), "tns_setup": stat("tns_setup", "mid"),
                     "wns_hold": stat("wns_hold", "mid"), "tns_hold": stat("tns_hold", "mid"),
                     "hold_violations": stat("hold_violations", "mid"), "area_um2": stat("area_um2", "mid"),
                     "buffers": stat("buffers", "mid")} if all(r.metrics.get("mid") for r in good) else None),
            # only present when the harness runs a stock repair after the measured one (EVO_FINAL_REPAIR_ARGS: DRV box)
            "final": ({"wns_setup": stat("wns_setup", "final"), "tns_setup": stat("tns_setup", "final"),
                       "wns_hold": stat("wns_hold", "final"), "area_um2": stat("area_um2", "final"),
                       "buffers": stat("buffers", "final"),
                       "drv": stat("drv_slew", "final")["mean"] + stat("drv_cap", "final")["mean"] + stat("drv_fanout", "final")["mean"],
                       "placement_violations": max(float(r.metrics.get("final_placement_violations", 0) or 0) for r in good)}
                      if all(r.metrics.get("final") for r in good) else None),
            "repair_ms": stat("repair_ms", "metrics") if all("repair_ms" in r.metrics for r in good) else None,
            "cpu_s": stat("cpu_s", "metrics") if all("cpu_s" in r.metrics for r in good) else None,
            "deterministic": (wns["max"] - wns["min"] < 1e-6) and (tns["max"] - tns["min"] < 1e-6),
            "evolve_counters": good[0].metrics.get("evolve_counters", {}),
            "repair_stats": good[0].metrics.get("repair_stats", {}),
            "dirs": [str(r.out_dir) for r in good],
        }
    return out
