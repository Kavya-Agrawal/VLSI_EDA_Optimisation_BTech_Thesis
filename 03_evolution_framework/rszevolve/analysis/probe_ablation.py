"""Controlled sensitivity probes: measure, per failing path, how much each resizer code block contributes.

For every design and every probe (stock repair_timing with one move type / policy switched off), the stock binary
repairs the same placed checkpoint and the worst-path report is saved. Contribution of block b to path p:
    c_b(p) = slack_full(p) - slack_without_b(p)        (> 0: block b helps p)
Regressing c_b on the path features gives an *empirical* feature-to-code sensitivity matrix, measured by
controlled experiment instead of learned from the planner's biased history. No agents involved.

    python -m rszevolve.analysis.probe_ablation checkpoints --jobs 14       # placed checkpoints (once)
    python -m rszevolve.analysis.probe_ablation run --jobs 14 [--variants stressed,nominal]
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..config import PATHS, Knobs
from ..util import log, read_json

DESIGNS = ["nangate45/gcd", "nangate45/aes", "nangate45/ibex", "nangate45/jpeg", "asap7/gcd", "asap7/aes", "sky130hd/gcd",
           "nangate45/dynamic_node", "asap7/riscv32i", "sky130hd/riscv32i", "nangate45/tinyRocket", "asap7/ibex",
           "asap7/jpeg", "asap7/ethmac", "sky130hd/aes", "sky130hd/jpeg"]
BASE_ARGS = "-setup -repair_tns 100 -verbose"
# probe name -> (extra repair_timing args, code block(s) it removes)
PROBES = {
    "full": ("", []),
    "no_pin_swap": ("-skip_pin_swap", ["SwapPinsGenerator"]),
    "no_cloning": ("-skip_gate_cloning", ["CloneGenerator"]),
    "no_buffering": ("-skip_buffering", ["BufferGenerator", "Rebuffer", "SplitLoadGenerator"]),
    "no_size_down": ("-skip_size_down", ["SizeDownGenerator"]),
    "no_unbuffer": ("-skip_buffer_removal", ["UnbufferGenerator"]),
    "no_vt_swap": ("-skip_vt_swap -skip_crit_vt_swap", ["VTSwapGenerator"]),
    "no_last_gasp": ("-skip_last_gasp", ["SetupLegacyPolicy::lastGasp"]),
    "parallel_eval": ("-phases PARALLEL_EVAL", ["SetupLegacyPolicy (replaced by parallel policy)"]),
    "legacy_then_pe": ('-phases "LEGACY PARALLEL_EVAL" -effort high', ["phase sequencing"]),
}
OUT = PATHS.root / "17_sensitivity" / "probes"
_SIZE = {"jpeg": 9, "ethmac": 9, "tinyRocket": 8, "ibex": 7, "riscv32i": 5, "dynamic_node": 5, "aes": 4, "gcd": 1}


def _order(keys):
    return sorted(keys, key=lambda k: -_SIZE.get(k.split("/")[1], 3))


def checkpoints(jobs: int) -> None:
    from ..eval.checkpoints import make_checkpoint, orfs_env, orfs_flow_dir, stock_binary_nospace
    knobs = Knobs.load() if hasattr(Knobs, "load") else Knobs()
    orfs_env(orfs_flow_dir()); stock_binary_nospace()
    from ..util import write_json

    def one(k):
        meta_path = PATHS.designs / k / "design.json"
        old = read_json(meta_path, {}) or {}
        try:
            # keep the stressed.sdc calibrated on the Mac (same clocks as all earlier results)
            make_checkpoint(k, knobs, force=True, calibrate=False)
            new = read_json(meta_path, {}) or {}
            if "stressed" in (old.get("sdc") or {}) and (PATHS.designs / k / "stressed.sdc").exists():
                new["sdc"]["stressed"] = old["sdc"]["stressed"]
                new["clock_period_ns"]["stressed"] = old["clock_period_ns"]["stressed"]
                if "stress_calibration" in old:
                    new["stress_calibration"] = old["stress_calibration"]
                write_json(meta_path, new)
        except Exception as e:      # noqa: BLE001
            log(f"checkpoint {k} FAILED: {e}")
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(one, _order(DESIGNS)))


def run(jobs: int, variants: list[str], probes: list[str]) -> None:
    from ..eval.run_eval import load_design, run_one
    knobs = Knobs.load() if hasattr(Knobs, "load") else Knobs()
    work = [(d, v, p) for d in _order(DESIGNS) for v in variants for p in probes]
    log(f"probes: {len(work)} runs, {jobs} parallel")
    def one(w):
        d, v, p = w
        out = OUT / v / d.replace("/", "__") / p
        if (read_json(out / "run.json", {}) or {}).get("ok"):
            return
        try:
            run_one(PATHS.openroad_stock, load_design(d), v, out, knobs,
                    repair_args=f"{BASE_ARGS} {PROBES[p][0]}".strip(), timeout=4 * 3600)
        except Exception as e:      # noqa: BLE001
            log(f"probe {d}/{v}/{p} FAILED: {e}")
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(one, work))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["checkpoints", "run"])
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--variants", default="stressed,nominal")
    ap.add_argument("--probes", default=",".join(PROBES))
    a = ap.parse_args()
    if a.cmd == "checkpoints":
        checkpoints(a.jobs)
    else:
        run(a.jobs, a.variants.split(","), a.probes.split(","))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
