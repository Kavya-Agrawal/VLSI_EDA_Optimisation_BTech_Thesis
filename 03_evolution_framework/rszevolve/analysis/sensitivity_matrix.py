"""Offline experiment: a dynamic feature-to-code "sensitivity matrix" for planning (proposal by the thesis author).

Idea under test
  Every failing timing path p is summarised as a feature vector x_p (technology-relative numbers). A matrix
  M (features x code blocks) says how strongly a change to code block b moves the slack of paths with feature f.
  For the current failing paths, score(b) = sum_p w_p * (x_p . M[:, b] + c_b), w_p = how badly p fails; the planner
  would then focus on the highest-scoring block. M is *dynamic*: evidence about block b decays whenever an accepted
  champion rewrites b, because b's code (and therefore its effect) has changed.

What this script measures, using only the 35 past iterations (no new runs)
  Samples: for iteration t, every endpoint present in both the candidate's and the then-champion's worst-path list
  -> (x_p from the champion's path, blocks touched by t's patch, y = slack change / clock period).
  Walk-forward evaluation: M is fitted on iterations < t and predicts iteration t's per-path slack changes.
  Compared with two baselines: B0 = predict 0, B1 = block mean only (no path features).
  Reported: per-iteration Spearman rank correlation (which paths improve), the sign accuracy on paths that
  moved, iteration-level correlation (does predicted mean gain track the real mean gain), and where the
  accepted iterations' blocks would have ranked.

Run:  python -m rszevolve.analysis.sensitivity_matrix  [--out 17_sensitivity/]
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ITER_DIR = ROOT / "10_agent_knowledge" / "iterations"
RES = ROOT / "06_evolved_results"
BASE = ROOT / "05_baseline_results"
CAND = ROOT / "02_openroad_evolved" / "candidates"

SLEW_SCALE = 1e-9            # path_report.tcl stored slews x1e9 (units bug); convert to ns
FEATURES = ["slack_per", "arrival_per", "stages", "log_fanout", "slew_max_per", "slew_mean_per", "hi_fanout_nets",
            "frac_buf_inv", "frac_compound", "frac_min_drive", "io_path", "skew_per", "slew_jump", "bottleneck",
            "repair_gain_per", "pins_per_stage"]
COMPOUND = re.compile(r"(?i)^(FA|HA|AOI|OAI|MUX|XOR|XNOR|MAJ|A2O|O2A|AO|OA)")
BUFINV = re.compile(r"(?i)(BUF|INV|CLKBUF|DLY)")


# ----------------------------------------------------------------------------------------------- features
def _drive(cell: str) -> float | None:
    for pat in (r"_X(\d+)$", r"x(\d+)(?:_|$)", r"xp(\d+)", r"_(\d+)$"):
        m = re.search(pat, cell)
        if m:
            v = float(m.group(1))
            return v / 100.0 if pat == r"xp(\d+)" else v
    return None


def _base_name(cell: str) -> str:
    c = re.sub(r"^sky130_fd_sc_\w+__", "", cell)
    return re.sub(r"(_X\d+|x\d+.*|xp\d+.*|_\d+)$", "", c)


def path_features(p: dict, period: float, shared: dict[str, int], n_paths: int) -> np.ndarray:
    pins = p.get("pins", [])
    outs = [x for x in pins if x.get("dir") == "output"]
    cells = [x.get("cell", "") for x in outs]
    drives = [d for d in (_drive(c) for c in cells) if d is not None]
    dmin = min(drives) if drives else None
    slews = [float(x.get("slew", 0.0)) * SLEW_SCALE for x in outs]
    jumps = [b / a for a, b in zip(slews, slews[1:]) if a > 1e-6]
    names = [_base_name(c) for c in cells]
    bott = max((shared.get(x["pin"], 1) for x in outs), default=1) / max(1, n_paths)
    start, end = str(p.get("startpoint", "")), str(p.get("endpoint", ""))
    v = {
        "slack_per": float(p.get("slack", 0.0)) / period,
        "arrival_per": float(p.get("arrival", 0.0)) / period,
        "stages": float(p.get("stages", 0)),
        "log_fanout": math.log1p(float(p.get("max_fanout", 0))),
        "slew_max_per": (max(slews) if slews else 0.0) / period,
        "slew_mean_per": (float(np.mean(slews)) if slews else 0.0) / period,
        "hi_fanout_nets": float(sum(1 for x in outs if int(x.get("fanout", 0)) >= 8)),
        "frac_buf_inv": sum(1 for n in names if BUFINV.search(n)) / max(1, len(names)),
        "frac_compound": sum(1 for n in names if COMPOUND.match(n)) / max(1, len(names)),
        "frac_min_drive": (sum(1 for d in drives if d == dmin) / len(drives)) if drives else 0.0,
        "io_path": 1.0 if ("/" not in start or "/" not in end) else 0.0,
        "skew_per": float(p.get("clk_skew", 0.0)) / period,
        "slew_jump": max(jumps) if jumps else 1.0,
        "bottleneck": bott,
        "repair_gain_per": (float(p.get("slack", 0.0)) - float(p.get("slack_before_repair", p.get("slack", 0.0)))) / period,
        "pins_per_stage": float(p.get("pin_count", 0)) / max(1, float(p.get("stages", 1))),
    }
    return np.array([v[f] for f in FEATURES], dtype=float)


def design_paths(paths: list[dict], period: float) -> dict[str, tuple[np.ndarray, float]]:
    """endpoint -> (feature vector, slack) for every path in a worst-path report."""
    shared: dict[str, int] = defaultdict(int)
    for p in paths:
        for x in p.get("pins", []):
            if x.get("dir") == "output":
                shared[x["pin"]] += 1
    return {p["endpoint"]: (path_features(p, period, shared, len(paths)), float(p.get("slack", 0.0))) for p in paths}


# ----------------------------------------------------------------------------------------------- history
def _iter_dir(t: int) -> Path | None:
    hits = sorted(RES.glob(f"{t:04d}_*"))
    reeval = [h for h in hits if h.name.endswith("_reeval")]
    return (reeval or hits or [None])[0]


def _paths_file(source: int, design: str) -> Path | None:
    key = design.replace("/", "__")
    if source == 0:
        f = BASE / key / "stressed_r0" / "paths_post.json"
    else:
        d = _iter_dir(source)
        f = d / "runs" / key / "stressed_r0" / "paths_post.json" if d else None
    return f if f and f.exists() else None


def _period(design: str) -> float | None:
    m = BASE / design.replace("/", "__") / "stressed_r0" / "metrics.json"
    if m.exists():
        return float(json.loads(m.read_text()).get("clock_period_ns") or 0) or None
    return None


def patch_blocks(t: int) -> dict[str, float]:
    """block (file stem) -> share of changed lines; also records functions for reporting."""
    hits = sorted(CAND.glob(f"{t:04d}_*"))
    if not hits or not (hits[0] / "candidate.patch").exists():
        return {}
    blocks: dict[str, float] = defaultdict(float)
    cur = None
    for line in (hits[0] / "candidate.patch").read_text(errors="replace").splitlines():
        if line.startswith("diff --git"):
            m = re.search(r"/rsz/(src/\S+?)\.(cc|hh|cpp|h)\s", line + " ")
            cur = Path(m.group(1)).name if m else None
        elif cur and (line.startswith("+") or line.startswith("-")) and not line.startswith(("+++", "---")):
            blocks[cur] += 1.0
    tot = sum(blocks.values())
    return {b: v / tot for b, v in blocks.items()} if tot else {}


def patch_functions(t: int) -> list[str]:
    hits = sorted(CAND.glob(f"{t:04d}_*"))
    if not hits or not (hits[0] / "candidate.patch").exists():
        return []
    funcs = re.findall(r"^@@[^@]*@@\s*(?:[\w:<>,\s\*&]*?\s)?([\w:~]+)\(", (hits[0] / "candidate.patch").read_text(errors="replace"), re.M)
    return sorted(set(funcs))


def load_samples() -> tuple[list[dict], dict[int, dict]]:
    iters = {}
    for f in sorted(ITER_DIR.glob("*.json")):
        d = json.loads(f.read_text())
        iters[int(d["iteration"])] = d
    champ = 0
    samples: list[dict] = []
    meta: dict[int, dict] = {}
    for t in sorted(iters):
        d = iters[t]
        blocks = patch_blocks(t)
        meta[t] = {"accepted": bool(d.get("accepted")), "cluster": d.get("cluster"), "champion_ref": champ,
                   "blocks": blocks, "functions": patch_functions(t), "title": d.get("title", "")}
        cdir = _iter_dir(t)
        if d.get("valid_experiment") and blocks and cdir is not None:
            for key in sorted(p.name for p in (cdir / "runs").glob("*__*")) if (cdir / "runs").exists() else []:
                design = key.replace("__", "/", 1)
                period = _period(design)
                ref_f, cand_f = _paths_file(champ, design), cdir / "runs" / key / "stressed_r0" / "paths_post.json"
                if not (period and ref_f and cand_f.exists()):
                    continue
                ref = design_paths(json.loads(ref_f.read_text()), period)
                cand = {p["endpoint"]: float(p.get("slack", 0.0)) for p in json.loads(cand_f.read_text())}
                for ep, (x, s_ref) in ref.items():
                    if ep in cand and s_ref < 0:          # failing paths of the reference only
                        samples.append({"t": t, "design": design, "x": x, "w": -s_ref / period,
                                        "y": (cand[ep] - s_ref) / period, "blocks": blocks})
        if d.get("accepted"):
            champ = t
    return samples, meta


# ----------------------------------------------------------------------------------------------- model
class SensitivityMatrix:
    """y ~ sum_b a_b (c_b + x . M[:, b]); ridge with per-sample weights; dynamic decay of rewritten blocks."""

    def __init__(self, blocks: list[str], lam: float = 3.0, decay: float = 0.5):
        self.blocks, self.lam, self.decay = blocks, lam, decay
        self.mu = self.sd = None
        self.coef = None

    def _design(self, X: np.ndarray, A: np.ndarray) -> np.ndarray:
        Z = (X - self.mu) / self.sd
        return np.hstack([A, (A[:, :, None] * Z[:, None, :]).reshape(len(X), -1)])

    def fit(self, X, A, y, sw):
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-9
        D = self._design(X, A)
        W = np.sqrt(sw)[:, None]
        reg = np.full(D.shape[1], self.lam); reg[:A.shape[1]] = 1e-3   # intercepts c_b barely shrunk
        self.coef = np.linalg.solve((D * W).T @ (D * W) + np.diag(reg), (D * W).T @ (y * W[:, 0]))
        return self

    def predict(self, X, A):
        return self._design(X, A) @ self.coef

    def matrix(self) -> np.ndarray:              # features x blocks
        B = len(self.blocks)
        return self.coef[B:].reshape(B, -1).T * 1.0


def _A(samples, blocks):
    idx = {b: i for i, b in enumerate(blocks)}
    A = np.zeros((len(samples), len(blocks)))
    for r, s in enumerate(samples):
        for b, v in s["blocks"].items():
            if b in idx:
                A[r, idx[b]] = v
    return A


def _spearman(a, b):
    if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
        return float("nan")
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def walk_forward(samples, meta, lam=3.0, decay=0.5, min_train_iters=4):
    blocks = sorted({b for s in samples for b in s["blocks"]})
    its = sorted({s["t"] for s in samples})
    rows = []
    for k, t in enumerate(its):
        train = [s for s in samples if s["t"] < t]
        test = [s for s in samples if s["t"] == t]
        if len({s["t"] for s in train}) < min_train_iters or not test:
            continue
        # dynamic weights: evidence about block b fades each time an accepted champion before t rewrote b
        rewrites = defaultdict(list)
        for u, m in meta.items():
            if m["accepted"] and u < t:
                for b in m["blocks"]:
                    rewrites[b].append(u)
        sw = np.array([np.prod([decay ** sum(1 for u in rewrites[b] if u >= s["t"]) for b in s["blocks"]]) * (0.2 + s["w"])
                       for s in train])
        Xtr, Atr, ytr = np.array([s["x"] for s in train]), _A(train, blocks), np.array([s["y"] for s in train])
        Xte, Ate, yte = np.array([s["x"] for s in test]), _A(test, blocks), np.array([s["y"] for s in test])
        model = SensitivityMatrix(blocks, lam, decay).fit(Xtr, Atr, ytr, sw)
        pm = model.predict(Xte, Ate)
        # B1: block means only
        b1 = SensitivityMatrix(blocks, 1e9, decay).fit(Xtr, Atr, ytr, sw).predict(Xte, Ate)
        moved = np.abs(yte) > 1e-4
        rows.append({"t": t, "n": len(test), "accepted": meta[t]["accepted"], "blocks": meta[t]["blocks"],
                     "spearman_M": _spearman(pm, yte), "spearman_B1": _spearman(b1, yte),
                     "sign_acc_M": float(np.mean(np.sign(pm[moved]) == np.sign(yte[moved]))) if moved.any() else float("nan"),
                     "sign_acc_B1": float(np.mean(np.sign(b1[moved]) == np.sign(yte[moved]))) if moved.any() else float("nan"),
                     "pred_mean_M": float(np.average(pm, weights=[s["w"] + 0.2 for s in test])),
                     "pred_mean_B1": float(np.average(b1, weights=[s["w"] + 0.2 for s in test])),
                     "real_mean": float(np.average(yte, weights=[s["w"] + 0.2 for s in test])),
                     "block_rank": _rank_blocks(model, blocks, Xte, [s["w"] for s in test], meta[t]["blocks"])})
    return rows, blocks


def _rank_blocks(model, blocks, X, w, chosen):
    """Score every block on the current failing paths; return the rank (1 = best) of the block t actually changed."""
    scores = []
    for i, b in enumerate(blocks):
        A = np.zeros((len(X), len(blocks))); A[:, i] = 1.0
        scores.append(float(np.average(model.predict(X, A), weights=np.array(w) + 0.2)))
    order = list(np.argsort(scores)[::-1])
    main = max(chosen, key=chosen.get) if chosen else None
    return (order.index(blocks.index(main)) + 1) if main in blocks else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "17_sensitivity"))
    ap.add_argument("--lam", type=float, default=3.0)
    ap.add_argument("--decay", type=float, default=0.5)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    samples, meta = load_samples()
    rows, blocks = walk_forward(samples, meta, a.lam, a.decay)
    nanmean = lambda v: float(np.nanmean([x for x in v if x == x])) if any(x == x for x in v) else float("nan")
    summ = {
        "samples": len(samples), "iterations_with_samples": len({s["t"] for s in samples}),
        "designs": sorted({s["design"] for s in samples}), "blocks": blocks, "features": FEATURES,
        "walk_forward_iterations": len(rows),
        "mean_spearman_M": nanmean([r["spearman_M"] for r in rows]), "mean_spearman_B1": nanmean([r["spearman_B1"] for r in rows]),
        "mean_sign_acc_M": nanmean([r["sign_acc_M"] for r in rows]), "mean_sign_acc_B1": nanmean([r["sign_acc_B1"] for r in rows]),
        "iter_level_corr_M": _spearman([r["pred_mean_M"] for r in rows], [r["real_mean"] for r in rows]),
        "iter_level_corr_B1": _spearman([r["pred_mean_B1"] for r in rows], [r["real_mean"] for r in rows]),
        "accepted_block_ranks": {r["t"]: r["block_rank"] for r in rows if r["accepted"]},
        "all_block_ranks": {r["t"]: r["block_rank"] for r in rows},
        "lam": a.lam, "decay": a.decay,
    }
    # full-history matrix for inspection
    blocks_all = summ["blocks"]
    X, A, y = np.array([s["x"] for s in samples]), _A(samples, blocks_all), np.array([s["y"] for s in samples])
    full = SensitivityMatrix(blocks_all, a.lam, a.decay).fit(X, A, y, np.array([0.2 + s["w"] for s in samples]))
    M = full.matrix()
    (out / "walk_forward.json").write_text(json.dumps(rows, indent=1, default=float))
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=float))
    np.savetxt(out / "matrix_full_history.csv", M, delimiter=",", header=",".join(blocks_all), comments="")
    (out / "functions_per_iteration.json").write_text(json.dumps({t: m["functions"] for t, m in meta.items()}, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if k not in ("features",)}, indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
