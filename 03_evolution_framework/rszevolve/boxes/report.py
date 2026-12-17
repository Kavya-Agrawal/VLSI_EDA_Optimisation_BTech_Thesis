"""Box baselines and the per-box statistics the planner sees.

For a harness with a measured pre-repair (HOLD: setup first, then hold), each design reports three states:
pre (as loaded) -> mid (after the preceding algorithm) -> post (after this box's algorithm)."""
from __future__ import annotations

from typing import Any

from ..config import PATHS, Knobs, designs_for_tier
from ..util import log, now_iso, write_text
from .registry import Box, save_box


def _m(block: dict[str, Any] | None, key: str) -> float | None:
    if not block:
        return None
    v = block.get(key)
    if isinstance(v, dict):
        return v.get("mean")
    return v


def _f(x: float | None, fmt: str) -> str:
    return "-" if x is None else format(x, fmt)


def hold_table(agg: dict[str, dict[str, Any]]) -> list[str]:
    rows = ["| design | period ns | hold viol pre | hold viol after setup | hold WNS after setup | hold viol after hold | "
            "hold TNS after hold | setup WNS mid -> post | setup TNS mid -> post | hold buffers | hold-buffer area um2 | "
            "hold ms | deterministic |", "|" + "---|" * 13]
    for k, a in sorted(agg.items()):
        if not a.get("ok"):
            rows.append(f"| {k} | FAILED: {a.get('error', '')[:80]} |" + " |" * 11)
            continue
        mid, post, pre = a.get("mid") or {}, a["post"], a.get("pre") or {}
        area = (_m(post, "area_um2") or 0) - (_m(mid, "area_um2") or _m(post, "area_um2") or 0)
        rows.append(
            f"| {k} | {a['period_ns']:.4g} | {_f(pre.get('hold_violations'), '.0f')} | {_f(_m(mid, 'hold_violations'), '.0f')} | "
            f"{_f(_m(mid, 'wns_hold'), '+.4f')} | {_f(_m(post, 'hold_violations'), '.0f')} | {_f(_m(post, 'tns_hold'), '+.4f')} | "
            f"{_f(_m(mid, 'wns_setup'), '+.4f')} -> {_f(_m(post, 'wns_setup'), '+.4f')} | "
            f"{_f(_m(mid, 'tns_setup'), '+.3f')} -> {_f(_m(post, 'tns_setup'), '+.3f')} | "
            f"{(a.get('repair_stats') or {}).get('hold_buffers_inserted', 0)} | {area:.1f} | "
            f"{_f(_m(a, 'repair_ms'), '.0f')} | {'yes' if a.get('deterministic') else 'NO'} |")
    return rows


def has_hold_work(a: dict[str, Any]) -> bool:
    """A design is informative for the HOLD box if hold violations exist when hold repair starts."""
    return bool(a.get("ok")) and ((_m(a.get("mid"), "hold_violations") or 0) > 0
                                  or ((a.get("repair_stats") or {}).get("hold_buffers_inserted") or 0) > 0)


def box_stats_markdown(knobs: Knobs, designs: list[str]) -> str:
    from ..eval.baseline import load_baseline
    agg = load_baseline().get("variants", {}).get(knobs.sdc_variant, {})
    agg = {k: v for k, v in agg.items() if k in designs}
    if not agg:
        return "(no baseline for this box yet: run `box baseline`)"
    if knobs.score_fn == "hold":
        return "\n".join(hold_table(agg))
    return "\n".join(f"- {k}: WNS {_f(_m(a.get('post'), 'wns_setup'), '+.4f')} TNS {_f(_m(a.get('post'), 'tns_setup'), '+.3f')}"
                     for k, a in sorted(agg.items()) if a.get("ok"))


def run_box_baseline(box: Box, knobs: Knobs, *, replicates: int = 2, variants: tuple[str, ...] = ("stressed",),
                     only: list[str] | None = None) -> dict[str, Any]:
    """Stock OpenROAD on this box's harness (must be called inside use_box). Records the training designs that
    actually exercise the algorithm (HOLD: hold violations present after setup repair) into box.json, and the hidden
    validation designs (box.val_pool(): with `val_pdks`, libraries never used in training)."""
    from ..eval.baseline import load_baseline, run_baseline
    train_pool, val_pool = box.train_pool(), box.val_pool()
    keys = only or list(dict.fromkeys(train_pool + val_pool))
    run_baseline("A", knobs, replicates=replicates, variants=variants, only=keys)
    data = load_baseline()
    agg = data.get("variants", {}).get(knobs.sdc_variant, {})
    md = [f"# {box.id} baseline (stock OpenROAD on this box's harness)", "",
          f"updated {now_iso()}; checkpoint `{knobs.checkpoint}`, propagated clock {knobs.propagated_clock}; "
          f"pre-repair `{knobs.pre_repair_args or '-'}`; measured repair `{knobs.repair_timing_args}`; variant `{knobs.sdc_variant}`", ""]
    if knobs.score_fn == "hold":
        train = [k for k in train_pool if has_hold_work(agg.get(k, {}))]
        dropped = [k for k in train_pool if k not in train]
        val = [k for k in val_pool if has_hold_work(agg.get(k, {}))] or [k for k in val_pool if (agg.get(k) or {}).get("ok")]
        md += hold_table(agg) + ["", f"Training libraries: {', '.join(box.spec.get('train_pdks') or ['tier A'])}; "
                                 f"hidden validation libraries: {', '.join(box.spec.get('val_pdks') or ['tier VAL'])}",
                                 f"Training designs with hold work ({len(train)}): {', '.join(train) or 'NONE'}",
                                 f"Dropped (no hold violations after setup repair): {', '.join(dropped) or 'none'}",
                                 f"Hidden validation designs: {', '.join(val) or 'none'}", ""]
        box.designs = train or None
        box.spec["val_designs"] = val
        save_box(box)
        if len(train) < 3:
            log(f"{box.id}: only {len(train)} training design(s) have hold violations; consider a -hold_margin stress")
    elif knobs.score_fn == "drv":   # training designs = those where repair_design has work (DRVs or buffers)
        rows = ["| design | period | DRV pre -> post | DRV buffers | area added um2 | setup WNS final | setup TNS final | "
                "repair_design ms | deterministic |", "|---|---|---|---|---|---|---|---|---|"]
        def work(a: dict[str, Any]) -> bool:
            return bool(a.get("ok")) and (float((a.get("pre") or {}).get("drv") or 0) > 0
                                          or ((a.get("repair_stats") or {}).get("drv_buffers_inserted") or 0) > 0)
        for k, a in sorted(agg.items()):
            if not a.get("ok"):
                rows.append(f"| {k} | FAILED: {a.get('error', '')[:80]} | | | | | | | |"); continue
            pre, post, fin = a.get("pre") or {}, a["post"], a.get("final") or {}
            added = (_m(post, "area_um2") or 0) - float(pre.get("area_um2") or _m(post, "area_um2") or 0)
            rows.append(f"| {k} | {a['period_ns']:.4g} | {float(pre.get('drv') or 0):.0f} -> {float(post.get('drv') or 0):.0f} | "
                        f"{(a.get('repair_stats') or {}).get('drv_buffers_inserted', 0)} | {added:.1f} | "
                        f"{_f(_m(fin, 'wns_setup'), '+.4f')} | {_f(_m(fin, 'tns_setup'), '+.3f')} | "
                        f"{_f(_m(a, 'repair_ms'), '.0f')} | {'yes' if a.get('deterministic') else 'NO'} |")
        train = [k for k in train_pool if work(agg.get(k) or {})]
        val = [k for k in val_pool if (agg.get(k) or {}).get("ok")]
        md += rows + ["", f"Training libraries: {', '.join(box.spec.get('train_pdks') or ['tier A'])}; "
                      f"hidden validation libraries: {', '.join(box.spec.get('val_pdks') or ['tier VAL'])}",
                      f"Training designs where repair_design has work ({len(train)}): {', '.join(train) or 'NONE'}",
                      f"Hidden validation designs: {', '.join(val) or 'none'}", ""]
        box.designs = train or None
        box.spec["val_designs"] = val
        save_box(box)
    else:   # setup-scored boxes: training designs = those where setup repair still has violations to work on
        rows = ["| design | period | endpoints | WNS pre -> post | TNS pre -> post | hold WNS post | area um2 | repair ms | deterministic |",
                "|---|---|---|---|---|---|---|---|---|"]
        for k, a in sorted(agg.items()):
            if not a.get("ok"):
                rows.append(f"| {k} | FAILED: {a.get('error', '')[:80]} | | | | | | | |"); continue
            p, pre = a["post"], a.get("pre") or {}
            rows.append(f"| {k} | {a['period_ns']:.4g} | {a['endpoints']} | {_f(pre.get('wns_setup'), '+.4f')} -> "
                        f"{_f(_m(p, 'wns_setup'), '+.4f')} | {_f(pre.get('tns_setup'), '+.3f')} -> {_f(_m(p, 'tns_setup'), '+.3f')} | "
                        f"{_f(_m(p, 'wns_hold'), '+.4f')} | {_f(_m(p, 'area_um2'), '.0f')} | {_f(_m(a, 'repair_ms'), '.0f')} | "
                        f"{'yes' if a.get('deterministic') else 'NO'} |")
        train = [k for k in train_pool if (agg.get(k) or {}).get("ok") and (_m(agg[k]["post"], "wns_setup") or 0) < 0]
        val = [k for k in val_pool if (agg.get(k) or {}).get("ok")]
        md += rows + ["", f"Training libraries: {', '.join(box.spec.get('train_pdks') or ['tier A'])}; "
                      f"hidden validation libraries: {', '.join(box.spec.get('val_pdks') or ['tier VAL'])}",
                      f"Training designs with setup work left ({len(train)}): {', '.join(train) or 'NONE'}",
                      f"Hidden validation designs: {', '.join(val) or 'none'}", ""]
        box.designs = train or None
        box.spec["val_designs"] = val
        save_box(box)
    write_text(PATHS.baseline / "SUMMARY.md", "\n".join(md) + "\n")
    log(f"{box.id}: baseline summary -> {PATHS.baseline / 'SUMMARY.md'}")
    return data
