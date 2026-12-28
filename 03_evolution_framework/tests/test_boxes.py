"""Algorithm boxes: ownership, composition (switches), PATHS scoping, ownership gate, soft audit, hold scoring,
and a stubbed end-to-end iteration that must write only inside its own box. No OpenROAD, no agents."""
import filecmp
import json
import shutil
from pathlib import Path

import pytest

from rszevolve import config
from rszevolve.boxes import registry
from rszevolve.boxes.registry import Box, agent_dirs, check_ownership, enforce_ownership, load_registry, use_box
from rszevolve.config import PATHS, Knobs

SNAP = PATHS.rsz_snapshot
needs_snapshot = pytest.mark.skipif(not (SNAP / "src").is_dir(), reason="rsz snapshot not present")


def _regular_files(root: Path) -> set[str]:
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and not p.is_symlink()}


@needs_snapshot
def test_real_ownership_is_disjoint_and_covers_hold():
    reg = load_registry()
    assert check_ownership(list(reg.values()), SNAP) == {}
    assert reg["B03_HOLD"].owned_files(SNAP) == ["src/RepairHold.cc", "src/RepairHold.hh"]
    # global sizing belongs to B06, not to B01 even though it lives under policy/
    assert not reg["B01_SETUP"].owns("src/policy/GlobalSizingPolicy.cc")
    assert reg["B06_GLOBAL_SIZING"].owns("src/policy/GlobalSizingPolicy.cc")
    assert not any(b.owns("src/Resizer.cc") for b in reg.values())        # frozen core


@needs_snapshot
def test_overlapping_ownership_detected():
    a = Box("A", "a", "a", "active", "box", owned=["RepairHold.*"])
    b = Box("B", "b", "b", "active", "box", owned=["Repair*"])
    assert "src/RepairHold.cc" in check_ownership([a, b], SNAP)


@needs_snapshot
def test_compose_all_stock_is_the_snapshot(tmp_path):
    from rszevolve.boxes.compose import compose, parse_switches
    tree = compose(parse_switches("all_stock" if (PATHS.boxes / "SWITCHES.json").exists() else ""), dest_root=tmp_path)
    assert _regular_files(tree) == _regular_files(SNAP)
    for rel in _regular_files(SNAP):
        assert filecmp.cmp(tree / rel, SNAP / rel, shallow=False), rel
    assert json.loads((tree.parent / "MANIFEST.json").read_text())["hash"] == "stock"


@needs_snapshot
@pytest.mark.skipif(not (PATHS.root / "02_openroad_evolved/champion_0035b/rsz/src").is_dir(), reason="35b not present")
def test_compose_setup_on_overlays_only_owned_changed_files(tmp_path):
    from rszevolve.boxes.compose import compose, parse_switches
    tree = compose(parse_switches({"B01_SETUP": 1}), dest_root=tmp_path)
    changed = sorted(rel for rel in _regular_files(SNAP) if not filecmp.cmp(tree / rel, SNAP / rel, shallow=False))
    assert changed and all(load_registry()["B01_SETUP"].owns(r) for r in changed)
    assert "src/policy/SetupLegacyPolicy.cc" in changed and "src/Optimizer.cc" in changed
    assert not any("RepairHold" in r for r in changed)


def test_use_box_rebinds_and_restores():
    box = load_registry()["B03_HOLD"]
    before = {n: getattr(PATHS, n) for n in registry.REBOUND}
    with use_box(box):
        assert registry.current_box() is box
        for n, v in box.paths().items():
            assert getattr(PATHS, n) == v
        assert PATHS.knowledge == PATHS.boxes / "B03_HOLD" / "knowledge"
        assert PATHS.champion == PATHS.boxes / "B03_HOLD" / "champion" / "rsz"
    assert registry.current_box() is None
    assert {n: getattr(PATHS, n) for n in registry.REBOUND} == before


def test_legacy_box_keeps_legacy_paths():
    before = PATHS.knowledge
    with use_box(load_registry()["B01_SETUP"]):
        assert PATHS.knowledge == before


def test_agent_dirs_are_box_scoped():
    reg = load_registry()
    with use_box(reg["B03_HOLD"]):
        dirs = agent_dirs(PATHS.knowledge, PATHS.baseline, PATHS.results, PATHS.original)
        txt = " ".join(str(d) for d in dirs)
        for other in reg:
            if other != "B03_HOLD":
                assert f"20_boxes/{other}" not in txt
        for legacy in ("10_agent_knowledge", "06_evolved_results", "11_agent_data", "09_agent_context"):
            assert legacy not in txt
        assert str(PATHS.boxes / "_shared") in txt


def test_box_tier_override():
    box = Box("BX", "x", "hold", "active", "box", owned=["RepairHold.*"], designs=["nangate45/gcd"])
    with use_box(box):
        assert config.designs_for_tier("BOX") == ["nangate45/gcd"]
    assert "BOX" not in config.TIER_OVERRIDES


def test_ownership_gate_reverts_out_of_box_edits(tmp_path):
    base = tmp_path / "base"; cand = tmp_path / "cand"
    for root in (base, cand):
        (root / "src").mkdir(parents=True)
        (root / "src" / "RepairHold.cc").write_text("hold v1\n")
        (root / "src" / "Optimizer.cc").write_text("opt v1\n")
    (cand / "src" / "RepairHold.cc").write_text("hold v2\n")        # allowed
    (cand / "src" / "Optimizer.cc").write_text("opt HACK\n")        # not owned -> reverted
    (cand / "src" / "NewFile.cc").write_text("new\n")               # not owned -> removed
    (cand / "HYPOTHESIS.md").write_text("notes\n")                  # allowed
    box = Box("B03_HOLD", "hold", "hold", "active", "box", owned=["RepairHold.*"])
    reverted = enforce_ownership(cand, base, box)
    assert set(reverted) == {"src/Optimizer.cc", "src/NewFile.cc"}
    assert (cand / "src" / "Optimizer.cc").read_text() == "opt v1\n"
    assert not (cand / "src" / "NewFile.cc").exists()
    assert (cand / "src" / "RepairHold.cc").read_text() == "hold v2\n"


def test_soft_audit_flags_foreign_reads(tmp_path):
    from rszevolve.boxes.audit import audit_iteration
    box = load_registry()["B03_HOLD"]
    (tmp_path / "planner.txt").write_text("I read 20_boxes/B04_DRV/knowledge/lessons.md for ideas")
    (tmp_path / "planner.prompt.md").write_text("20_boxes/B04_DRV/knowledge (our own prompt, ignored)")
    res = audit_iteration(box, tmp_path)
    assert not res["clean"] and {h["owner"] for h in res["hits"]} == {"B04_DRV"}
    assert all(h["file"] == "planner.txt" for h in res["hits"])
    (tmp_path / "planner.txt").write_text("only my own box: 20_boxes/B03_HOLD/knowledge/lessons.md")
    assert audit_iteration(box, tmp_path)["clean"]


def _hagg(wns, tns, hold_viol=0, hold_tns=0.0, area_post=110.0, area_mid=100.0, det=True):
    return {"ok": True, "period_ns": 1.0, "endpoints": 100, "deterministic": det,
            "mid": {"area_um2": {"mean": area_mid}},
            "post": {"wns_setup": {"mean": wns}, "tns_setup": {"mean": tns}, "wns_hold": {"mean": 0.01},
                     "tns_hold": {"mean": hold_tns}, "hold_violations": {"mean": hold_viol}, "drv": 0,
                     "area_um2": {"mean": area_post}, "placement_violations": 0}}


def test_judge_hold_objective_and_gates():
    from rszevolve.eval.score import judge_for, judge_hold
    k = Knobs(); k.score_fn = "hold"
    assert judge_for(k) is judge_hold
    ref = {"d": _hagg(-0.10, -5.0)}
    # less setup damage + half the hold-buffer area -> accepted
    v = judge_hold({"d": _hagg(-0.09, -4.0, area_post=105.0)}, ref, k)
    assert v.accepted and v.score > 0 and v.per_design["d"]["hold_area_rel"] == pytest.approx(-0.5)
    # cheaper but leaves hold violations -> rejected by the gate
    v = judge_hold({"d": _hagg(-0.09, -4.0, hold_viol=3, hold_tns=-0.02)}, ref, k)
    assert not v.accepted and any("hold" in r for r in v.reasons)
    # identical -> no gain
    assert not judge_hold({"d": _hagg(-0.10, -5.0)}, ref, k).accepted


def test_box_prompts_fill_every_box_placeholder():
    import re
    box = load_registry()["B03_HOLD"]
    with use_box(box):
        vals = registry.placeholders()
        for name in ("planner.md", "coder.md", "evaluator.md", "coder_fix.md", "coder_applicability.md"):
            txt = registry.fill((PATHS.prompts / name).read_text(), vals)
            left = set(re.findall(r"\{\{(BOX_[A-Z_]+|OUTSIDE_MAP|OTHER_BOXES|GRAPHIFY_GRAPH)\}\}", txt))
            assert not left, (name, left)


@needs_snapshot
def test_stubbed_box_iteration_writes_only_inside_the_box(tmp_path, monkeypatch):
    """Init a throw-away 20_boxes in tmp, run one orchestrator iteration with every agent/build/eval stubbed,
    and check the records land in that box (and nothing in the legacy folders changes)."""
    from rszevolve import orchestrator
    from rszevolve.agents import coder as coder_mod
    from rszevolve.agents.planner import Hypothesis
    from rszevolve.boxes.init import init_boxes
    from rszevolve.eval.candidate import CandidateEval
    from rszevolve.eval.score import Verdict

    monkeypatch.setattr(PATHS, "boxes", tmp_path / "20_boxes")
    init_boxes()
    box = load_registry()["B02_TARGETS"]
    legacy_ledger = (PATHS.knowledge / "hypotheses_ledger.md")
    legacy_before = legacy_ledger.read_text() if legacy_ledger.exists() else None

    h = Hypothesis("targets", "shared-driver ranking", "test hypothesis", ["src/RepairTargetCollector.cc"], "", "", "", [], "plan")
    monkeypatch.setattr(orchestrator, "plan", lambda *a, **k: (h, {"result": "ok", "provider": "stub"}))

    def fake_code(iteration, hyp, knobs, *, log_dir, budget_cap_usd=None):
        cand = coder_mod.new_candidate_dir(iteration, hyp.cluster)
        rsz = cand / "rsz"
        (rsz / "src" / "RepairTargetCollector.cc").write_text((rsz / "src" / "RepairTargetCollector.cc").read_text() + "\n// evolved\n")
        (rsz / "src" / "Optimizer.cc").write_text("// out-of-box edit\n")      # must be reverted by the gate
        coder_mod.box_gate(rsz)
        patch = coder_mod.make_patch(rsz)
        return coder_mod.CodeResult(rsz, None, ["src/RepairTargetCollector.cc"], "stub", patch, {"result": "ok", "provider": "stub"})
    monkeypatch.setattr(orchestrator.coder_mod, "code", fake_code)

    class B:  # build result stub
        ok = True; errors = []; seconds = 0.0
        def diagnostics(self): return ""
    monkeypatch.setattr(orchestrator, "build_candidate", lambda *a, **k: B())

    def fake_eval(rsz_dir, knobs, *, tag, **kw):
        out = PATHS.results / tag; out.mkdir(parents=True, exist_ok=True)
        v = Verdict(False, -0.001, ["stub: no gain"], {})
        return CandidateEval(tag, out, None, None, {}, v, v, {})
    monkeypatch.setattr(orchestrator, "evaluate", fake_eval)

    def fake_feedback(iteration, tag, cluster, hyp, ce, knobs, *, log_dir):
        (ce.out_dir / "feedback.md").write_text("stub feedback")
        return "stub feedback", {"lesson": "stub lesson"}
    monkeypatch.setattr(orchestrator, "make_feedback", fake_feedback)

    from rszevolve.budget import Budget
    with use_box(box):
        b = Budget.load(PATHS.agent_data / "budget.json", budget_usd=0)
        entry = orchestrator.run_iteration(1, "A", ["nangate45/gcd"], box.harness_knobs(), b, replicates=1)
        orchestrator._box_audit(1)
        cand_rsz = PATHS.candidates / "0001_targets" / "rsz"
        assert (cand_rsz / "src" / "Optimizer.cc").read_text() == (SNAP / "src" / "Optimizer.cc").read_text()
        assert "evolved" in (cand_rsz / "src" / "RepairTargetCollector.cc").read_text()
        assert (PATHS.knowledge / "iterations" / "0001.json").exists()
        assert "shared-driver" in (PATHS.knowledge / "hypotheses_ledger.md").read_text()
        assert (PATHS.agent_data / "0001" / "leak_audit.json").exists()
        assert str(tmp_path) in entry["results_dir"]
    assert (legacy_ledger.read_text() if legacy_ledger.exists() else None) == legacy_before


def test_hold_box_cross_library_split():
    box = load_registry()["B02_TARGETS"]
    train, val = box.train_pool(), box.val_pool()
    assert train and val and not set(train) & set(val)
    assert {d.split("/")[0] for d in train} <= {"nangate45", "asap7"}
    assert {d.split("/")[0] for d in val} == {"sky130hd"}
    assert not (set(train) | set(val)) & set(box.test_pool())       # TEST tier never used in the loop
    with use_box(box):
        assert config.designs_for_tier("BOXVAL") == (box.spec.get("val_designs") or val)
        assert box.harness_knobs().val_tier == "BOXVAL"
    assert "BOXVAL" not in config.TIER_OVERRIDES


def _dagg(wns_final, drv_post=0, pre_area=100.0, post_area=110.0, final_area=120.0):
    return {"ok": True, "period_ns": 1.0, "endpoints": 100, "deterministic": True,
            "pre": {"area_um2": pre_area, "drv": 50},
            "post": {"wns_setup": {"mean": -0.3}, "tns_setup": {"mean": -9.0}, "wns_hold": {"mean": 0.01},
                     "drv": drv_post, "area_um2": {"mean": post_area}, "placement_violations": 0},
            "final": {"wns_setup": {"mean": wns_final}, "tns_setup": {"mean": -5.0}, "wns_hold": {"mean": 0.01},
                      "drv": 0, "area_um2": {"mean": final_area}, "placement_violations": 0}}


def test_judge_drv_objective_and_gates():
    from rszevolve.eval.score import judge_drv, judge_for
    k = Knobs(); k.score_fn = "drv"
    assert judge_for(k) is judge_drv
    ref = {"d": _dagg(-0.10)}
    v = judge_drv({"d": _dagg(-0.09, post_area=105.0)}, ref, k)          # better final timing, half the DRV area
    assert v.accepted and v.per_design["d"]["drv_area_rel"] == pytest.approx(-5.0 / 110.0)   # vs whole design area
    v = judge_drv({"d": _dagg(-0.05, drv_post=4)}, ref, k)               # leaves DRVs -> rejected by the gate
    assert not v.accepted and any("DRV" in r for r in v.reasons)


def test_every_active_box_has_its_own_harness_and_texts():
    reg = load_registry()
    active = [b for b in reg.values() if b.status == "active"]
    assert {b.id for b in active} >= {"B02_TARGETS", "B04_DRV", "B05_REBUFFER"}
    harness = {b.id: (b.knobs.get("checkpoint"), b.knobs.get("repair_cmd", "repair_timing"), b.knobs.get("score_fn"))
               for b in active}
    assert harness["B04_DRV"] == ("gp", "repair_design", "drv")
    assert harness["B05_REBUFFER"][2] == "setup" and reg["B05_REBUFFER"].knobs["setup_w_area"] > 0
    from rszevolve.boxes.init import _seeds
    for b in active:
        assert _seeds(b.id).get("contract") and _seeds(b.id).get("rulebase"), b.id
        assert b.train_pool() and b.val_pool()


def test_each_box_builds_and_evaluates_its_own_binary(monkeypatch):
    """Box loops run in parallel on one build dir: a box must never evaluate another box's binary."""
    import os
    monkeypatch.delenv("OPENROAD_EVOLVED", raising=False)
    default = PATHS.openroad_evolved
    reg = load_registry()
    seen = set()
    for bid in ("B02_TARGETS", "B04_DRV", "B05_REBUFFER"):
        with use_box(reg[bid]):
            p = PATHS.openroad_evolved
            assert p.name == f"openroad_evolved_{bid}" and p != default
            seen.add(p)
    assert len(seen) == 3
    assert "OPENROAD_EVOLVED" not in os.environ and PATHS.openroad_evolved == default


def test_box_uses_its_own_openroad_source_when_ready(tmp_path, monkeypatch):
    import os
    monkeypatch.setenv("BOX_OPENROAD_SRC_ROOT", str(tmp_path))
    monkeypatch.delenv("OPENROAD_SRC", raising=False)
    shared = PATHS.openroad_src
    reg = load_registry()
    (tmp_path / "B02_TARGETS" / "OpenROAD").mkdir(parents=True)
    (tmp_path / "B02_TARGETS" / "OpenROAD" / ".box_ready").write_text("")
    (tmp_path / "B04_DRV" / "OpenROAD").mkdir(parents=True)          # not ready -> shared tree
    with use_box(reg["B02_TARGETS"]):
        assert PATHS.openroad_src == tmp_path / "B02_TARGETS" / "OpenROAD"
        assert os.environ["OPENROAD_SRC"] == str(tmp_path / "B02_TARGETS" / "OpenROAD")
    with use_box(reg["B04_DRV"]):
        assert PATHS.openroad_src == shared
    assert PATHS.openroad_src == shared and "OPENROAD_SRC" not in os.environ
