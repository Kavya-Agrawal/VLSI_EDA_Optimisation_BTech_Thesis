"""Paired, fail-closed scoring of a candidate against a reference (baseline or champion).

score(design) = 0.5 * (WNS_cand - WNS_ref) / period + 0.5 * (TNS_cand - TNS_ref) / (period * endpoints)
    (WNS/TNS are negative numbers; a positive score means the candidate is better)
tier score   = mean over designs that ran on both sides
Guards (any one rejects regardless of score): a design failed to evaluate, non-deterministic results,
hold WNS worse than reference by > tolerance, more DRV violations than allowed, placement illegal,
area growth above tolerance."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..config import Knobs


@dataclass
class Verdict:
    accepted: bool
    score: float
    reasons: list[str] = field(default_factory=list)
    per_design: dict[str, dict[str, Any]] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {"accepted": self.accepted, "score": round(self.score, 6), "reasons": self.reasons, "per_design": self.per_design}


def design_score(cand: dict[str, Any], ref: dict[str, Any], wns_weight: float = 0.7, area_weight: float = 0.0) -> dict[str, Any]:
    period = float(cand.get("period_ns") or ref.get("period_ns") or 1.0)
    eps = max(1, int(cand.get("endpoints") or ref.get("endpoints") or 1))
    cw, rw = cand["post"]["wns_setup"]["mean"], ref["post"]["wns_setup"]["mean"]
    ct, rt = cand["post"]["tns_setup"]["mean"], ref["post"]["tns_setup"]["mean"]
    d_wns = (cw - rw) / period
    d_tns = (ct - rt) / (period * eps)
    ca, ra = cand["post"]["area_um2"]["mean"], ref["post"]["area_um2"]["mean"]
    rel_area = (ca - ra) / ra if ra > 0 else 0.0
    return {
        "score": wns_weight * d_wns + (1.0 - wns_weight) * d_tns - area_weight * max(-1.0, min(1.0, rel_area)),
        "d_wns_frac_period": d_wns, "area_rel": rel_area,
        "wns_cand": cw, "wns_ref": rw, "tns_cand": ct, "tns_ref": rt,
        "d_wns_ns": cw - rw, "d_tns_ns": ct - rt,
        "d_wns_pct_period": 100.0 * d_wns, "d_tns_pct": (100.0 * (ct - rt) / abs(rt)) if rt else 0.0,
        "hold_cand": cand["post"]["wns_hold"]["mean"], "hold_ref": ref["post"]["wns_hold"]["mean"],
        "drv_cand": cand["post"]["drv"], "drv_ref": ref["post"]["drv"],
        "area_cand": cand["post"]["area_um2"]["mean"], "area_ref": ref["post"]["area_um2"]["mean"],
        "placement_violations": cand["post"]["placement_violations"],
        "deterministic": cand.get("deterministic", True),
    }


def judge(cand_agg: dict[str, dict[str, Any]], ref_agg: dict[str, dict[str, Any]], knobs: Knobs, *,
          require_gain: bool = True) -> Verdict:
    reasons: list[str] = []
    per: dict[str, dict[str, Any]] = {}
    scores: list[float] = []
    for key, ref in ref_agg.items():
        cand = cand_agg.get(key)
        if not cand or not cand.get("ok"):
            reasons.append(f"{key}: candidate evaluation failed ({(cand or {}).get('error', 'missing')})")
            continue
        if not ref.get("ok"):
            continue
        ds = design_score(cand, ref, knobs.wns_weight, knobs.setup_w_area)
        per[key] = ds
        scores.append(ds["score"])
        if require_gain and ds["d_wns_frac_period"] < -knobs.max_wns_regression_frac:
            reasons.append(f"{key}: WNS worse than reference by {-100*ds['d_wns_frac_period']:.2f}% of the period (limit {100*knobs.max_wns_regression_frac:.2f}%)")
        if not ds["deterministic"]:
            reasons.append(f"{key}: non-deterministic results across replicates")
        if ds["hold_cand"] < min(ds["hold_ref"], 0.0) - knobs.hold_wns_tolerance_ns:
            reasons.append(f"{key}: hold WNS regressed {ds['hold_ref']:+.4f} -> {ds['hold_cand']:+.4f} ns")
        if ds["drv_cand"] > ds["drv_ref"] + knobs.drv_tolerance:
            reasons.append(f"{key}: DRV violations {ds['drv_ref']:.0f} -> {ds['drv_cand']:.0f}")
        if ds["placement_violations"] > 0:
            reasons.append(f"{key}: placement has {ds['placement_violations']:.0f} violations after legalization")
        if ds["area_ref"] > 0 and (ds["area_cand"] - ds["area_ref"]) / ds["area_ref"] * 100.0 > knobs.area_tolerance_pct:
            reasons.append(f"{key}: area grew {100.0*(ds['area_cand']-ds['area_ref'])/ds['area_ref']:.1f}% (> {knobs.area_tolerance_pct}%)")
    if not scores:
        return Verdict(False, 0.0, reasons or ["no design could be compared"], per)
    total = sum(scores) / len(scores)
    worst = min(per.values(), key=lambda d: d["score"]) if per else None
    if require_gain and worst is not None and worst["score"] < -knobs.max_design_regression:
        wk = min(per, key=lambda k: per[k]["score"])
        reasons.append(f"{wk}: regresses {worst['score']:+.5f} vs reference (limit -{knobs.max_design_regression}); "
                       "trade-offs that win on one design and lose on another tend not to generalise")
    if require_gain and total < knobs.min_score_gain:
        reasons.append(f"score {total:+.5f} below required gain {knobs.min_score_gain:+.5f}")
    return Verdict(not reasons, total, reasons, per)


def _mean(block: dict[str, Any], key: str, default: float = 0.0) -> float:
    v = block.get(key, default)
    return float(v.get("mean", default)) if isinstance(v, dict) else float(v if v is not None else default)


def hold_design_score(cand: dict[str, Any], ref: dict[str, Any], knobs: Knobs) -> dict[str, Any]:
    """HOLD box objective, measured after `repair_timing -setup` (mid) and `repair_timing -hold` (post).

    Hold must stay fixed (gated separately); the score rewards what hold repair costs the design:
      score = w_wns * dWNS_setup/period + w_tns * dTNS_setup/(period*endpoints) - w_area * rel. change of hold-buffer area
    hold-buffer area = area(post) - area(mid), i.e. everything the hold step added."""
    period = float(cand.get("period_ns") or ref.get("period_ns") or 1.0)
    eps = max(1, int(cand.get("endpoints") or ref.get("endpoints") or 1))
    cp, rp = cand["post"], ref["post"]
    cm, rm = cand.get("mid") or {}, ref.get("mid") or {}
    cw, rw = _mean(cp, "wns_setup"), _mean(rp, "wns_setup")
    ct, rt = _mean(cp, "tns_setup"), _mean(rp, "tns_setup")
    c_hold_area = _mean(cp, "area_um2") - (_mean(cm, "area_um2") if cm else _mean(cp, "area_um2"))
    r_hold_area = _mean(rp, "area_um2") - (_mean(rm, "area_um2") if rm else _mean(rp, "area_um2"))
    d_wns = (cw - rw) / period
    d_tns = (ct - rt) / (period * eps)
    rel_area = (c_hold_area - r_hold_area) / r_hold_area if r_hold_area > 1e-9 else 0.0
    score = knobs.hold_w_wns * d_wns + knobs.hold_w_tns * d_tns - knobs.hold_w_area * max(-1.0, min(1.0, rel_area))
    return {
        "score": score, "d_wns_frac_period": d_wns, "wns_cand": cw, "wns_ref": rw, "tns_cand": ct, "tns_ref": rt,
        "d_wns_ns": cw - rw, "d_tns_ns": ct - rt, "d_wns_pct_period": 100.0 * d_wns,
        "d_tns_pct": (100.0 * (ct - rt) / abs(rt)) if rt else 0.0,
        "hold_cand": _mean(cp, "wns_hold"), "hold_ref": _mean(rp, "wns_hold"),
        "hold_tns_cand": _mean(cp, "tns_hold"), "hold_tns_ref": _mean(rp, "tns_hold"),
        "hold_viol_cand": _mean(cp, "hold_violations"), "hold_viol_ref": _mean(rp, "hold_violations"),
        "hold_area_cand": c_hold_area, "hold_area_ref": r_hold_area, "hold_area_rel": rel_area,
        "hold_buffers_cand": (cand.get("repair_stats") or {}).get("hold_buffers_inserted"),
        "hold_buffers_ref": (ref.get("repair_stats") or {}).get("hold_buffers_inserted"),
        "drv_cand": cp.get("drv", 0), "drv_ref": rp.get("drv", 0),
        "area_cand": _mean(cp, "area_um2"), "area_ref": _mean(rp, "area_um2"),
        "placement_violations": cp.get("placement_violations", 0),
        "deterministic": cand.get("deterministic", True),
    }


def judge_hold(cand_agg: dict[str, dict[str, Any]], ref_agg: dict[str, dict[str, Any]], knobs: Knobs, *,
               require_gain: bool = True) -> Verdict:
    """Same fail-closed structure as judge(), with the HOLD box objective and hold-specific guards."""
    reasons: list[str] = []
    per: dict[str, dict[str, Any]] = {}
    scores: list[float] = []
    for key, ref in ref_agg.items():
        cand = cand_agg.get(key)
        if not cand or not cand.get("ok"):
            reasons.append(f"{key}: candidate evaluation failed ({(cand or {}).get('error', 'missing')})")
            continue
        if not ref.get("ok"):
            continue
        ds = hold_design_score(cand, ref, knobs)
        per[key] = ds
        scores.append(ds["score"])
        if ds["hold_viol_cand"] > ds["hold_viol_ref"] + knobs.hold_violation_tolerance:
            reasons.append(f"{key}: hold-violating endpoints {ds['hold_viol_ref']:.0f} -> {ds['hold_viol_cand']:.0f} after hold repair")
        margin = knobs.hold_margin_period_frac * float(cand.get("period_ns") or 0.0)
        if margin > 0 and ds["hold_cand"] < min(ds["hold_ref"], margin) - knobs.hold_tns_tolerance_ns:
            reasons.append(f"{key}: hold WNS {ds['hold_cand']:+.4f} does not reach the hold margin target "
                           f"{min(ds['hold_ref'], margin):+.4f} met by the reference")
        if ds["hold_tns_cand"] < min(ds["hold_tns_ref"], 0.0) - knobs.hold_tns_tolerance_ns:
            reasons.append(f"{key}: residual hold TNS {ds['hold_tns_ref']:+.4f} -> {ds['hold_tns_cand']:+.4f} ns")
        if require_gain and ds["d_wns_frac_period"] < -knobs.max_wns_regression_frac:
            reasons.append(f"{key}: setup WNS after hold repair worse by {-100*ds['d_wns_frac_period']:.2f}% of the period "
                           f"(limit {100*knobs.max_wns_regression_frac:.2f}%)")
        if not ds["deterministic"]:
            reasons.append(f"{key}: non-deterministic results across replicates")
        if ds["drv_cand"] > ds["drv_ref"] + knobs.drv_tolerance:
            reasons.append(f"{key}: DRV violations {ds['drv_ref']:.0f} -> {ds['drv_cand']:.0f}")
        if ds["placement_violations"] > 0:
            reasons.append(f"{key}: placement has {ds['placement_violations']:.0f} violations after legalization")
        if ds["area_ref"] > 0 and (ds["area_cand"] - ds["area_ref"]) / ds["area_ref"] * 100.0 > knobs.area_tolerance_pct:
            reasons.append(f"{key}: area grew {100.0*(ds['area_cand']-ds['area_ref'])/ds['area_ref']:.1f}% (> {knobs.area_tolerance_pct}%)")
    if not scores:
        return Verdict(False, 0.0, reasons or ["no design could be compared"], per)
    total = sum(scores) / len(scores)
    if require_gain and per:
        wk = min(per, key=lambda k: per[k]["score"])
        if per[wk]["score"] < -knobs.max_design_regression:
            reasons.append(f"{wk}: regresses {per[wk]['score']:+.5f} vs reference (limit -{knobs.max_design_regression})")
    if require_gain and total < knobs.min_score_gain:
        reasons.append(f"score {total:+.5f} below required gain {knobs.min_score_gain:+.5f}")
    return Verdict(not reasons, total, reasons, per)


def drv_design_score(cand: dict[str, Any], ref: dict[str, Any], knobs: Knobs) -> dict[str, Any]:
    """DRV box objective. repair_design runs as "post"; a stock setup repair follows as "final".
      gate : DRV after repair_design (and after the final repair) not more than the reference
      score: 0.7 dWNS_final/period + 0.3 dTNS_final/(period*endpoints) - w_area x rel. change of repair_design's area
    i.e. legal netlists whose buffering leaves the following timing repair better off, with fewer buffers."""
    period = float(cand.get("period_ns") or ref.get("period_ns") or 1.0)
    eps = max(1, int(cand.get("endpoints") or ref.get("endpoints") or 1))
    cf, rf = cand.get("final") or cand["post"], ref.get("final") or ref["post"]
    cw, rw = _mean(cf, "wns_setup"), _mean(rf, "wns_setup")
    ct, rt = _mean(cf, "tns_setup"), _mean(rf, "tns_setup")
    c_added = _mean(cand["post"], "area_um2") - float((cand.get("pre") or {}).get("area_um2") or _mean(cand["post"], "area_um2"))
    r_added = _mean(ref["post"], "area_um2") - float((ref.get("pre") or {}).get("area_um2") or _mean(ref["post"], "area_um2"))
    d_wns, d_tns = (cw - rw) / period, (ct - rt) / (period * eps)
    # area repair_design adds, as a fraction of the whole design's area (relative to the added area itself, a 4 um2
    # saving on a 90,000 um2 design counted as -77% and dominated the score)
    design_area = _mean(ref["post"], "area_um2") or 1.0
    rel_area = (c_added - r_added) / design_area
    score = knobs.wns_weight * d_wns + (1 - knobs.wns_weight) * d_tns - knobs.drv_w_area * max(-1.0, min(1.0, rel_area))
    return {"score": score, "d_wns_frac_period": d_wns, "wns_cand": cw, "wns_ref": rw, "tns_cand": ct, "tns_ref": rt,
            "d_wns_ns": cw - rw, "d_tns_ns": ct - rt, "d_wns_pct_period": 100.0 * d_wns,
            "d_tns_pct": (100.0 * (ct - rt) / abs(rt)) if rt else 0.0,
            "drv_post_cand": cand["post"].get("drv", 0), "drv_post_ref": ref["post"].get("drv", 0),
            "drv_final_cand": cf.get("drv", 0), "drv_final_ref": rf.get("drv", 0),
            "drv_area_cand": c_added, "drv_area_ref": r_added, "drv_area_rel": rel_area,
            "drv_buffers_cand": (cand.get("repair_stats") or {}).get("drv_buffers_inserted"),
            "drv_buffers_ref": (ref.get("repair_stats") or {}).get("drv_buffers_inserted"),
            "hold_cand": _mean(cf, "wns_hold"), "hold_ref": _mean(rf, "wns_hold"),
            "area_cand": _mean(cf, "area_um2"), "area_ref": _mean(rf, "area_um2"),
            "placement_violations": max(float(cand["post"].get("placement_violations", 0) or 0), float(cf.get("placement_violations", 0) or 0)),
            "deterministic": cand.get("deterministic", True)}


def judge_drv(cand_agg: dict[str, dict[str, Any]], ref_agg: dict[str, dict[str, Any]], knobs: Knobs, *,
              require_gain: bool = True) -> Verdict:
    reasons: list[str] = []
    per: dict[str, dict[str, Any]] = {}
    scores: list[float] = []
    for key, ref in ref_agg.items():
        cand = cand_agg.get(key)
        if not cand or not cand.get("ok"):
            reasons.append(f"{key}: candidate evaluation failed ({(cand or {}).get('error', 'missing')})")
            continue
        if not ref.get("ok"):
            continue
        ds = drv_design_score(cand, ref, knobs)
        per[key] = ds
        scores.append(ds["score"])
        if ds["drv_post_cand"] > ds["drv_post_ref"] + knobs.drv_tolerance:
            reasons.append(f"{key}: DRV violations after repair_design {ds['drv_post_ref']:.0f} -> {ds['drv_post_cand']:.0f}")
        if ds["drv_final_cand"] > ds["drv_final_ref"] + knobs.drv_tolerance:
            reasons.append(f"{key}: DRV violations after the following timing repair {ds['drv_final_ref']:.0f} -> {ds['drv_final_cand']:.0f}")
        if require_gain and ds["d_wns_frac_period"] < -knobs.max_wns_regression_frac:
            reasons.append(f"{key}: setup WNS after the following timing repair worse by {-100*ds['d_wns_frac_period']:.2f}% of the period")
        if not ds["deterministic"]:
            reasons.append(f"{key}: non-deterministic results across replicates")
        if ds["hold_cand"] < min(ds["hold_ref"], 0.0) - knobs.hold_wns_tolerance_ns:
            reasons.append(f"{key}: hold WNS regressed {ds['hold_ref']:+.4f} -> {ds['hold_cand']:+.4f}")
        if ds["placement_violations"] > 0:
            reasons.append(f"{key}: placement has {ds['placement_violations']:.0f} violations after legalization")
        if ds["area_ref"] > 0 and (ds["area_cand"] - ds["area_ref"]) / ds["area_ref"] * 100.0 > knobs.area_tolerance_pct:
            reasons.append(f"{key}: area grew {100.0*(ds['area_cand']-ds['area_ref'])/ds['area_ref']:.1f}% (> {knobs.area_tolerance_pct}%)")
    if not scores:
        return Verdict(False, 0.0, reasons or ["no design could be compared"], per)
    total = sum(scores) / len(scores)
    if require_gain and per:
        wk = min(per, key=lambda k: per[k]["score"])
        if per[wk]["score"] < -knobs.max_design_regression:
            reasons.append(f"{wk}: regresses {per[wk]['score']:+.5f} vs reference (limit -{knobs.max_design_regression})")
    if require_gain and total < knobs.min_score_gain:
        reasons.append(f"score {total:+.5f} below required gain {knobs.min_score_gain:+.5f}")
    return Verdict(not reasons, total, reasons, per)


def judge_for(knobs: Knobs):
    """The judge matching the active harness (knobs.score_fn)."""
    return {"setup": judge, "hold": judge_hold, "drv": judge_drv}[knobs.score_fn]


def summarize(v: Verdict) -> str:
    lines = [f"{'ACCEPT' if v.accepted else 'REJECT'}  score={v.score:+.5f}"]
    for key, ds in v.per_design.items():
        extra = (f"  hold-buf area {ds['hold_area_ref']:.1f} -> {ds['hold_area_cand']:.1f} um2"
                 f"  hold viol {ds['hold_viol_ref']:.0f} -> {ds['hold_viol_cand']:.0f}") if "hold_area_ref" in ds else ""
        if "drv_area_ref" in ds:
            extra = (f"  DRV-buffer area {ds['drv_area_ref']:.1f} -> {ds['drv_area_cand']:.1f} um2"
                     f"  DRV {ds['drv_post_ref']:.0f} -> {ds['drv_post_cand']:.0f}")
        lines.append(f"  {key:18s} WNS {ds['wns_ref']:+.4f} -> {ds['wns_cand']:+.4f} ns  "
                     f"TNS {ds['tns_ref']:+.3f} -> {ds['tns_cand']:+.3f} ns{extra}  score {ds['score']:+.5f}")
    for r in v.reasons:
        lines.append(f"  ! {r}")
    return "\n".join(lines)
