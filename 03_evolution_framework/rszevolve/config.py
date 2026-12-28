"""Paths and knobs. The repo layout is fixed (numbered folders); knobs come from config/default.json
and can be overridden by CLI flags or environment variables (see tools/env.sh)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any

FRAMEWORK_DIR = Path(__file__).resolve().parent.parent          # 03_evolution_framework
ROOT = Path(os.environ.get("ROOT", FRAMEWORK_DIR.parent)).resolve()


def _env_path(name: str, default: Path) -> Path:
    v = os.environ.get(name)
    return Path(v).expanduser().resolve() if v else default


@dataclass
class Paths:
    root: Path = ROOT
    docs: Path = ROOT / "00_docs"
    original: Path = ROOT / "01_openroad_original"
    rsz_snapshot: Path = ROOT / "01_openroad_original" / "rsz_snapshot"
    evolved: Path = ROOT / "02_openroad_evolved"
    champion: Path = ROOT / "02_openroad_evolved" / "champion" / "rsz"
    candidates: Path = ROOT / "02_openroad_evolved" / "candidates"
    lineage: Path = ROOT / "02_openroad_evolved" / "lineage.json"
    framework: Path = FRAMEWORK_DIR
    benchmarks: Path = ROOT / "04_benchmarks"
    designs: Path = ROOT / "04_benchmarks" / "designs"
    tiers: Path = ROOT / "04_benchmarks" / "tiers.json"
    orfs_runs: Path = ROOT / "04_benchmarks" / "orfs_runs"
    baseline: Path = ROOT / "05_baseline_results"
    results: Path = ROOT / "06_evolved_results"
    viz: Path = ROOT / "07_visualizations"
    graphify: Path = ROOT / "08_graphify"
    context: Path = ROOT / "09_agent_context"
    knowledge: Path = ROOT / "10_agent_knowledge"
    agent_data: Path = ROOT / "11_agent_data"
    val_hidden: Path = ROOT / "15_validation_hidden"   # hidden validation runs (never readable by agents)
    boxes: Path = ROOT / "20_boxes"                    # isolated per-algorithm evolution boxes (rszevolve.boxes)
    tools: Path = ROOT / "tools"
    openroad_src: Path = field(default_factory=lambda: _env_path("OPENROAD_SRC", ROOT / "external" / "OpenROAD"))
    orfs_src: Path = field(default_factory=lambda: _env_path("ORFS_SRC", ROOT / "external" / "OpenROAD-flow-scripts"))
    build: Path = field(default_factory=lambda: _env_path("BUILD_DIR", ROOT / "build"))
    tcl: Path = FRAMEWORK_DIR / "rszevolve" / "eval" / "tcl"
    prompts: Path = FRAMEWORK_DIR / "rszevolve" / "agents" / "prompts"
    context_prompts: Path = FRAMEWORK_DIR / "rszevolve" / "context" / "prompts"

    @property
    def openroad_stock(self) -> Path:
        return _env_path("OPENROAD_STOCK", self.build / "bin" / "openroad_stock")

    @property
    def openroad_evolved(self) -> Path:
        return _env_path("OPENROAD_EVOLVED", self.build / "bin" / "openroad_evolved")

    @property
    def claude_bin(self) -> str:
        v = os.environ.get("CLAUDE_BIN")
        if v:
            return v
        import shutil, glob
        if shutil.which("claude"):
            return "claude"
        cands = sorted(glob.glob(os.path.expanduser("~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude")))
        return cands[-1] if cands else "claude"

    @property
    def codex_bin(self) -> str:
        v = os.environ.get("CODEX_BIN")
        if v:
            return v
        import shutil, glob
        if shutil.which("codex"):
            return "codex"
        cands = sorted(glob.glob(os.path.expanduser("~/.vscode/extensions/openai.chatgpt-*/bin/macos-*/codex")))
        return cands[-1] if cands else "codex"

    @property
    def antigravity_bin(self) -> str:
        v = os.environ.get("ANTIGRAVITY_BIN")
        if v:
            return v
        import shutil
        for cand in ("agy", os.path.expanduser("~/.local/bin/agy")):
            if shutil.which(cand):
                return cand
        return "agy"

    @property
    def yosys(self) -> str:
        return os.environ.get("YOSYS_EXE") or "yosys"

    @property
    def gmake(self) -> str:
        """GNU make >= 4.3 is required by ORFS (grouped targets). macOS ships 3.81."""
        import shutil
        for c in (os.environ.get("GMAKE"), "gmake", "/opt/homebrew/bin/gmake", "/usr/local/bin/gmake", "make"):
            if c and shutil.which(c):
                return c
        return "make"

    @property
    def nospace_root(self) -> Path:
        """ORFS make/Tcl break on paths with spaces. If the repo path has any, use a symlink in $HOME."""
        if " " not in str(self.root):
            return self.root
        link = Path(os.environ.get("PV_NOSPACE_LINK", Path.home() / ".pv_rsz_evolve_root"))
        if not link.exists() or link.resolve() != self.root.resolve():
            try:
                if link.is_symlink() or link.exists():
                    link.unlink()
                link.symlink_to(self.root)
            except OSError:
                return self.root
        return link

    @property
    def workdir(self) -> Path:
        """Real (not symlinked) space-free scratch area for tools that cannot handle spaces (ORFS).
        Same as build/ when the repo path has no spaces."""
        if " " not in str(self.root):
            return self.build / "work"
        return Path(os.environ.get("PV_WORKDIR", Path.home() / "pv_rsz_evolve_work"))

    def nospace(self, p: Path) -> Path:
        """Re-express a path inside the repo through nospace_root."""
        p = Path(p).resolve()
        try:
            rel = p.relative_to(self.root.resolve())
        except ValueError:
            return p
        return self.nospace_root / rel


@dataclass
class Knobs:
    """Everything a user may want to tune. Defaults in config/default.json."""
    # models
    planner_model: str = "opus"
    coder_model: str = "opus"
    evaluator_model: str = "sonnet"
    context_model: str = "sonnet"
    # agent limits
    planner_max_turns: int = 30
    coder_max_turns: int = 80
    evaluator_max_turns: int = 20
    repair_attempts: int = 3
    applicability_repairs: int = 1
    lec_enabled: bool = True                    # formal equivalence pre vs post repair for every candidate run
    lec_timeout_s: int = 1800
    lec_reject_unknown: bool = False            # True: also reject when LEC cannot decide (strict mode)             # rounds to make a never-applied mechanism act (fix provider order)                   # compile-error fix rounds per candidate
    # evaluation
    repair_timing_args: str = "-setup -repair_tns 100 -verbose"
    # harness selection (a box overrides these; defaults = the original setup loop, unchanged)
    eval_script: str = "eval_repair_timing.tcl"   # under rszevolve/eval/tcl
    checkpoint: str = "placed"                    # which design.json checkpoint: "placed" (3_5_place_dp) | "cts" (4_1_cts, pre-repair)
    pre_repair_args: str = ""                     # optional repair_timing call before the measured one (its result = "mid")
    repair_cmd: str = "repair_timing"             # the measured command (DRV box: repair_design)
    final_repair_args: str = ""                   # optional stock repair_timing after the measured one (result = "final")
    propagated_clock: bool = False                # set_propagated_clock [all_clocks] after loading (post-CTS checkpoints)
    score_fn: str = "setup"                       # "setup" (score.judge) | "hold" (score.judge_hold) | "drv" (score.judge_drv)
    setup_w_area: float = 0.0                     # setup score: - w x relative change of total area (0 = legacy score)
    drv_w_area: float = 0.5                       # drv score: - w x (change of the area repair_design adds) / design area
    # hold objective (score_fn == "hold"): keep hold fixed, minimise setup damage and hold-buffer area
    hold_w_wns: float = 0.5
    hold_w_tns: float = 0.3
    hold_w_area: float = 0.02                     # x relative change of hold-buffer area (10% less area = +0.002)
    hold_tns_tolerance_ns: float = 0.001          # residual hold TNS may not be worse than reference by more than this
    hold_violation_tolerance: int = 0             # residual hold-violating endpoints allowed above reference
    max_cpu_ratio: float = 0.0                    # >0: reject if total CPU time of the runs > ratio x reference (0 = off)
    max_cpu_ratio_design: float = 0.0             # >0: reject if any design with >= 20 s reference CPU exceeds this ratio
    hold_margin_period_frac: float = 0.0          # >0: add `-hold_margin frac*period` to a -hold repair (over-fix target,
                                                  # like ORFS HOLD_SLACK_MARGIN; scales with each design's clock/units)
    eval_timeout_s: int = 1800
    build_timeout_s: int = 7200
    path_count: int = 20                       # worst paths reported per design
    sdc_variant: str = "stressed"              # which SDC the loop scores on
    stressed_wns_target_ratio: float = -0.08   # calibrate stressed period so stock post-repair WNS ~= -8% of period
    # acceptance
    min_score_gain: float = 0.002              # paired score must beat champion by this much
    hold_wns_tolerance_ns: float = 0.005
    wns_weight: float = 0.7                    # score = w*dWNS/period + (1-w)*dTNS/(period*endpoints)
    max_wns_regression_frac: float = 0.005     # no design's WNS may get worse than champion by >0.5% of period
    max_design_regression: float = 0.0005
    val_tier: str = "VAL"                       # hidden validation tier ("" disables the generalisation gate)
    val_tolerance: float = 0.0                  # validation score vs champion must be >= -val_tolerance      # any single design may lose at most this score vs champion
    near_miss_min_gain: float = 0.0002         # per-design gain that earns a place in near_misses.md
    drv_tolerance: int = 0                     # extra DRV violations allowed vs champion
    area_tolerance_pct: float = 10.0           # candidate may grow area by at most this %
    # unit tests (bazel targets, pass/fail) and smoke tcl tests (must not crash/error)
    bazel_unit_tests: list[str] = field(default_factory=lambda: [
        "//src/rsz/test:cpp_tests", "//src/rsz/test:TestResizer", "//src/rsz/test:TestPreChecks",
        "//src/rsz/test:TestSkewBudget", "//src/rsz/test:TestInsertBuffer", "//src/rsz/test:TestNestedJournal",
    ])
    smoke_tcl_tests: list[str] = field(default_factory=lambda: [
        "repair_setup1", "repair_setup2", "repair_setup3", "repair_setup4", "repair_setup5",
        "repair_hold1", "repair_hold2", "repair_hold3", "repair_design1", "repair_design2",
        # hierarchical netlists: module pins appear on nets (champion 23 crashed on these, found on held-out ASAP7)
        "repair_setup4_hier", "repair_setup9_hier", "split_load_hier", "repair_setup_split_load_hier_only",
    ])
    # graphify
    graphify_bin: str = "graphify"

    @classmethod
    def load(cls, path: Path | None = None, overrides: dict[str, Any] | None = None) -> "Knobs":
        k = cls()
        p = path or (FRAMEWORK_DIR / "config" / "default.json")
        if p.exists():
            for key, val in json.loads(p.read_text()).items():
                if hasattr(k, key) and not key.startswith("_"):
                    setattr(k, key, val)
        # Per-run environment overrides: RSZ_CODER_MODEL=opus, RSZ_MIN_SCORE_GAIN=0.0005, ...
        for f in fields(cls):
            env = os.environ.get("RSZ_" + f.name.upper())
            if env is None:
                continue
            cur = getattr(k, f.name)
            if isinstance(cur, bool):
                setattr(k, f.name, env.lower() in ("1", "true", "yes"))
            elif isinstance(cur, int):
                setattr(k, f.name, int(env))
            elif isinstance(cur, float):
                setattr(k, f.name, float(env))
            elif isinstance(cur, str):
                setattr(k, f.name, env)
        for key, val in (overrides or {}).items():
            if val is not None and hasattr(k, key):
                setattr(k, key, val)
        return k


PATHS = Paths()


def load_tiers() -> dict[str, list[str]]:
    d = json.loads(PATHS.tiers.read_text())
    return {k: v for k, v in d.items() if isinstance(v, list)}


TIER_OVERRIDES: dict[str, list[str]] = {}   # e.g. {"BOX": [...]} while a box is active (boxes.registry.use_box)


def designs_for_tier(tier: str) -> list[str]:
    if tier in TIER_OVERRIDES:
        return list(TIER_OVERRIDES[tier])
    tiers = load_tiers()
    if tier == "all":
        seen: list[str] = []
        for t in ("A", "B", "C"):
            for d in tiers.get(t, []):
                if d not in seen:
                    seen.append(d)
        return seen
    if tier not in tiers:
        raise SystemExit(f"unknown tier {tier!r}; known: {sorted(tiers)}")
    return list(tiers[tier])
