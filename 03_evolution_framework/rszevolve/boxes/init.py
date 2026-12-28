"""Create / refresh 20_boxes/: registry, switch vectors, the shared outside view, and each box's skeleton.
Active boxes (layout "box", status "active") also get their private context seeded and their champion initialised
to the original OpenROAD code. Existing knowledge, candidates, results and champions are never overwritten."""
from __future__ import annotations

import shutil
from pathlib import Path

from ..config import PATHS
from ..util import log, now_iso, read_json, write_json, write_text
from .defs import BOXES, FROZEN_NOTE
from .registry import Box, box_from_spec, check_ownership, load_registry, use_box

SKELETON = ("context", "knowledge", "champion", "baseline", "candidates", "results", "agent_data", "val_hidden")

RESIZER_MAP = """# The Resizer (OpenROAD `src/rsz`) — the outside view shared by every box

Read-only orientation for all boxes. Each box evolves ONE algorithm; every other box runs original OpenROAD code
unless its switch is 1. Nothing here is another box's private knowledge.

## Where the Resizer runs in the ORFS flow (one linear pipeline; nothing runs in parallel)

```
SYNTH        eliminate_dead_logic
FLOORPLAN    repair_tie_fanout -> repair_timing -setup  (restricted: unbuffer,sizeup,swap,vt_swap; no placement yet)
PLACEMENT    remove_buffers -> buffer_ports -> timing-driven global placement
               (inside it, repeatedly: repair_design -> rebuffer -> read slacks -> UNDO; slacks become net weights)
             -> repair_design            [B04_DRV, uses B05_REBUFFER]
CTS          repair_clock_inverters -> clock_tree_synthesis (+repair_clock_nets) -> detailed_placement
             -> repair_timing = setup repair [B01_SETUP, uses B02_TARGETS + B05_REBUFFER]
                                then hold repair [B03_HOLD]           -> detailed_placement
GLOBAL ROUTE global_route -> repair_design [B04] -> incremental route
             -> repair_timing = setup [B01] then hold [B03] -> incremental route
             -> asap7 only: repair_timing -setup -sequence "vt_swap reroute"   (others: recover_power [B07], off by default)
DETAILED ROUTE / FINAL (the Resizer is not called again)
```

Order matters: repair_design (electrically legal) -> setup repair (fast enough) -> hold repair (not too fast).
Each algorithm's output is the next one's input. Every Resizer algorithm trusts `estimate_parasitics`
(wire RC from placement, later from global routes) and OpenSTA timing.

## The boxes

| Box | Algorithm | Owns (src/rsz/src/) | Runs at | Input -> Output |
|---|---|---|---|---|
{rows}

{frozen}

## Switches
`20_boxes/SWITCHES.json` holds named switch vectors. Switch 1 = the box's current champion code, 0 = original
OpenROAD. A vector is composed into one rsz tree (`rszevolve box compose`) and built into one binary. While a box
evolves, every other box is at 0.
"""


def _rows() -> str:
    out = []
    for b in BOXES:
        own = ", ".join(b["owned"]) + (f" (except {', '.join(b['owned_exclude'])})" if b.get("owned_exclude") else "")
        out.append(f"| `{b['id']}` | {b['name']} | {own} | {'; '.join(b['call_points'])} | {b['inputs']} -> {b['outputs']} |")
    return "\n".join(out)


def _box_md(b: Box) -> str:
    s = b.spec
    lines = [f"# {b.id} — {b.name}", "", f"status: **{b.status}**  |  layout: `{b.layout}`", "",
             *([f"**Parked.** {s['parked_reason']}", ""] if s.get("parked_reason") else []),
             f"**Goal.** {s.get('goal', '')}", "", f"**Objective.** {s.get('objective', '')}", "",
             f"**Entry point.** `{s.get('entry', '')}`", "",
             "**Runs at (ORFS).** " + "; ".join(s.get("call_points", [])), "",
             f"**Input.** {s.get('inputs', '')}", "", f"**Output.** {s.get('outputs', '')}", "",
             *([f"**Library split (library-agnostic check).** train on {', '.join(s['train_pdks'])}; hidden validation "
                f"on {', '.join(s.get('val_pdks') or [])} (never seen in training, PASS/FAIL only).", ""]
               if s.get("train_pdks") else []),
             "**Owned files (only these can change).** " + ", ".join(f"`src/{p}`" for p in b.owned)
             + (f" except " + ", ".join(f"`src/{p}`" for p in b.owned_exclude) if b.owned_exclude else ""), ""]
    if b.layout == "legacy":
        lines += ["**Where its material lives (registered in place, nothing moved).** context `09_agent_context/`, "
                  "knowledge `10_agent_knowledge/`, champion `02_openroad_evolved/champion/`, candidates "
                  "`02_openroad_evolved/candidates/`, results `06_evolved_results/`, agent data `11_agent_data/`, "
                  "baseline `05_baseline_results/`.", "",
                  f"**Evolved version used when its switch is 1.** `{b.champion_tree}` ({b.champion_label}).", ""]
    else:
        lines += ["**Folders.** `context/` (dossier `algorithms/<cluster>.md`, file cards, graph slice, contract), "
                  "`knowledge/` (private lessons/ledger), `champion/` (current best: full `rsz/` tree + champion.json), "
                  "`baseline/`, `candidates/`, `results/`, `agent_data/`.", ""]
    if b.knobs:
        lines += ["**Harness (knob overrides).**", "", "```json", __import__("json").dumps(b.knobs, indent=1), "```", ""]
    return "\n".join(lines)


def _boxes_md(reg: dict[str, Box]) -> str:
    lines = ["# Boxes — public summaries", "", "Status and goal of every box. Internal knowledge of a box is private to it.", ""]
    for b in reg.values():
        champ = read_json(b.dir / "champion" / "champion.json", {}) or {}
        cl = b.champion_label or (f"iteration {champ.get('iteration', 0)}" if champ else "original OpenROAD")
        lines.append(f"- **{b.id}** ({b.name}) — {b.status}. Goal: {b.spec.get('goal', '')} Current champion: {cl}.")
    return "\n".join(lines) + "\n"


GLOBAL_GOAL = """# Global goal shared by every box

**The final product is one evolved Resizer**: every box switched to 1 at the same time, built into one OpenROAD,
must beat original OpenROAD on **post-route** (sign-off) timing, across **all three libraries** (nangate45, asap7,
sky130hd), including designs and a library no agent ever trained on, without breaking area, power, DRC or runtime.

What that means for your box:
1. **Win locally, honestly.** Improve your box's own objective on its own harness; every gate is a hard limit.
2. **Do not export cost.** Your output is the next algorithm's input (see RESIZER_MAP.md). A gain that only moves
   work or damage to another box (more setup damage for setup repair to undo, more area or congestion for routing,
   more hold work, slower runtime) is not a gain and will show up when the switches are combined.
3. **Stay composable.** Other boxes evolve in parallel against original code and are later combined with yours: keep
   your public interfaces and their meaning, and do not depend on another box's private behaviour.
4. **Stay general.** No design, instance or cell names, no constants fitted to one library: the composed Resizer is
   judged on held-out designs and libraries.
5. **Stay deterministic and bounded.** Same input, same output; deterministic work limits, never wall-clock time.
6. **Do not slow the tool down.** CPU time of the harness runs is a hard gate: at most 1.2x the reference in total
   and 1.5x on any large design. A QoR gain bought with double runtime is rejected (an earlier setup champion was
   ~2x slower; that must not happen again).

After the per-box loops, the switch combinations (all 0, single boxes, pairs, all 1) are built and compared up to
post-route; interactions between boxes are measured there.
"""


HOLD_CONTRACT = """# Evaluation contract — B03_HOLD

How every HOLD candidate is measured (stock OpenROAD for everything except `src/RepairHold.*`):

1. Load the **post-CTS, pre-repair** checkpoint (`cts.odb`: ORFS 4_1_cts with SKIP_CTS_REPAIR_TIMING=1), the
   stressed SDC, the platform RC; `set_propagated_clock [all_clocks]`; `estimate_parasitics -placement`.  -> **pre**
2. `repair_timing -setup -repair_tns 100 -verbose` (original setup repair; this box does not own it).    -> **mid**
3. `repair_timing -hold -verbose` (YOUR algorithm).                                                         -> **post**
4. `detailed_placement`, `check_placement`, `estimate_parasitics -placement`, reports; LEC pre vs post netlist.

This mirrors the CTS-stage call of ORFS (`repair_timing` = setup then hold), split so each half is measurable.

**Hard gates (any one rejects):** hold-violating endpoints after step 3 not more than the reference; residual hold
TNS not worse than the reference (1 ps tolerance); setup WNS after step 3 not worse than the reference by more than
0.5% of the period on any design; no new DRV; legal placement; deterministic across replicates; logically
equivalent; area growth <= 10%; build + rsz unit tests + hold/setup smoke tests pass; RSZ_EVOLVE counters printed.

**Score (higher is better, mean over training designs, must beat the box champion by >= 0.0003 (min_score_gain)):**
`0.5 * dWNS_setup/period + 0.3 * dTNS_setup/(period*endpoints) - 0.02 * (relative change of hold-buffer area)`,
measured after step 3 vs the reference; hold-buffer area = area(post) - area(mid). A design may not regress by more
than 0.0005. Candidates must also not be worse than the champion on hidden validation designs (PASS/FAIL only).
"""

HOLD_RULEBASE = """# Rulebase — B03_HOLD (self-evolving)

Rules marked [fixed] are safety constraints and cannot be removed by agents.

## Safety [fixed]
- Edit only `src/RepairHold.cc` and `src/RepairHold.hh`. Other edits are reverted automatically.
- Hold fixes may only insert delay buffers / resize cells: the netlist function must stay identical.
- Every hold violation the stock algorithm fixes must still be fixed (gate). Never trade residual hold slack for score.
- Placement must stay legalizable; no new DRV; deterministic decisions (no wall-clock, no unseeded randomness).

## Method
- The lever is *cost*: setup slack consumed by hold buffers, number/size of hold buffers, where they are placed.
- Think about the shared fan-in/fan-out: one buffer at a shared point can fix several endpoints at once.
- Respect what setup repair just did (it ran immediately before): do not undo its gains.
"""

HOLD_DIRECTIONS = """# Directions — B03_HOLD

Starting point (iteration 1): stock RepairHold fixes hold violations endpoint by endpoint, worst first, inserting
the hold buffer chosen by delay/area along the fast path with a setup-slack guard. Promising directions:
- **Shared-point buffering**: choose insertion points that cover many violating endpoints (common fan-in of the fast
  paths) instead of one buffer per endpoint.
- **Setup-aware placement of delay**: put delay where setup slack is largest along the path, not at a fixed point.
- **Buffer selection by delay-per-area**: pick the cell (or resize instead of insert) that gives the needed delay
  with least area / least setup impact; consider resizing a driver down when it has hold-critical fanout only.
- **Global budgeting**: compute the hold deficit per endpoint first, then solve a covering problem over candidate
  insertion points before inserting anything.
"""


def _seeds(box_id: str) -> dict[str, str]:
    from .seeds import SEEDS
    if box_id == "B03_HOLD":
        return {"contract": HOLD_CONTRACT, "rulebase": HOLD_RULEBASE, "directions": HOLD_DIRECTIONS}
    return SEEDS.get(box_id, {})


def init_boxes(*, force: bool = False) -> None:
    root = PATHS.boxes
    root.mkdir(parents=True, exist_ok=True)
    shared = root / "_shared"
    shared.mkdir(exist_ok=True)
    for spec in BOXES:
        d = root / spec["id"]
        d.mkdir(exist_ok=True)
        p = d / "box.json"
        if force or not p.exists():
            keep = read_json(p, {}) or {}
            merged = {**spec, **{k: keep[k] for k in ("designs", "val_designs") if keep.get(k)}}
            write_json(p, merged)
    reg = load_registry()
    conflicts = check_ownership(list(reg.values()), PATHS.rsz_snapshot)
    if conflicts:
        raise SystemExit(f"box ownership overlaps: {conflicts}")
    for b in reg.values():
        write_text(b.dir / "BOX.md", _box_md(b))
        if b.layout == "legacy":
            continue
        for sub in SKELETON:
            (b.dir / sub).mkdir(exist_ok=True)
        if b.status == "active":
            _seed_active(b, force=force)
    write_text(shared / "RESIZER_MAP.md", RESIZER_MAP.replace("{rows}", _rows()).replace("{frozen}", FROZEN_NOTE))
    write_text(shared / "GLOBAL_GOAL.md", GLOBAL_GOAL)
    for name, dst in (("00_BIG_PICTURE.md", "RESIZER_BIG_PICTURE.md"), ("GLOSSARY.md", "GLOSSARY.md")):
        src = PATHS.root / "09_agent_context" / name
        if src.exists():
            shutil.copy2(src, shared / dst)
    write_text(shared / "BOXES.md", _boxes_md(reg))
    write_json(root / "REGISTRY.json", {"generated": now_iso(), "boxes": {b.id: {
        "name": b.name, "status": b.status, "layout": b.layout, "owned": b.owned, "owned_exclude": b.owned_exclude,
        "owned_files": b.owned_files(PATHS.rsz_snapshot)} for b in reg.values()}})
    sw = root / "SWITCHES.json"
    if force or not sw.exists():
        ids = list(reg)
        write_json(sw, {"note": "1 = box champion code, 0 = original OpenROAD; boxes not listed are 0",
                        "vectors": {"all_stock": {}, "setup_only": {"B01_SETUP": 1}, "hold_only": {"B03_HOLD": 1},
                                    "setup_hold": {"B01_SETUP": 1, "B03_HOLD": 1}, "all_evolved": {i: 1 for i in ids}}})
    write_text(root / "README.md", "# 20_boxes — isolated per-algorithm evolution boxes\n\n"
               "See `_shared/RESIZER_MAP.md` for the map, `REGISTRY.json` for ownership, `SWITCHES.json` for switch "
               "vectors, and each `<BOX>/BOX.md`. Commands: `python -m rszevolve box --help`.\n")
    log(f"boxes initialised under {root} ({', '.join(f'{b.id}:{b.status}' for b in reg.values())})")


def _outline(path: Path, rel: str) -> str:
    """Includes, classes and function definitions with line numbers: a cheap map of an owned source file."""
    import re
    lines = path.read_text(errors="replace").splitlines()
    inc = [l.strip() for l in lines if l.startswith("#include")]
    defs = []
    sig = re.compile(r"^(?:[\w:<>,\*&~ ]+\s+)?([\w:~]+::[\w~]+|class\s+\w+|struct\s+\w+)\s*(\(|\{|$|:)")
    for i, l in enumerate(lines, 1):
        if l and not l[0].isspace() and not l.startswith(("//", "#", "}", "namespace", "using")) and sig.match(l):
            defs.append(f"- L{i}: `{l.strip()[:140]}`")
    return (f"# {rel} — outline (generated from the original source, {len(lines)} lines)\n\n"
            f"## Includes\n" + "\n".join(f"- `{x}`" for x in inc) + "\n\n## Definitions\n" + "\n".join(defs) + "\n")


def _seed_active(b: Box, *, force: bool) -> None:
    """Private context + original-code champion for an active box (only what is missing, unless force)."""
    ctx = b.dir / "context"
    legacy = PATHS.root / "09_agent_context"
    (ctx / "algorithms").mkdir(parents=True, exist_ok=True)
    (ctx / "files").mkdir(exist_ok=True)
    seeds = _seeds(b.id)
    dossier = ctx / "algorithms" / f"{b.cluster}.md"
    if force or not dossier.exists():
        src = legacy / "algorithms" / f"{b.cluster}.md"
        write_text(dossier, seeds.get("dossier") or (src.read_text() if src.exists() else f"# {b.name}\n\n(dossier to be written)\n"))
    lc = (read_json(legacy / "clusters.json", {}) or {}).get("clusters", {}).get(b.cluster, {})
    owned_src = [rel[len("src/"):] for rel in b.owned_files(PATHS.rsz_snapshot)]
    readonly = [r for r in lc.get("readonly_context", []) if r not in owned_src]
    write_json(ctx / "clusters.json", {"generated": now_iso(), "box": b.id, "clusters": {b.cluster: {
        "question": b.spec.get("goal", ""), "editable": owned_src, "readonly_context": readonly,
        "tests": lc.get("tests", [])}}})
    for rel in owned_src + readonly:
        card = legacy / "files" / (rel.replace("/", "__") + ".md")
        if card.exists() and (force or not (ctx / "files" / card.name).exists()):
            shutil.copy2(card, ctx / "files" / card.name)
    for rel in owned_src:                       # deterministic outline of every owned file (no LLM cost)
        out = ctx / "files" / (rel.replace("/", "__") + ".outline.md")
        if force or not out.exists():
            write_text(out, _outline(PATHS.rsz_snapshot / "src" / rel, rel))
    if seeds.get("contract") and (force or not (ctx / "EVAL_CONTRACT.md").exists()):
        write_text(ctx / "EVAL_CONTRACT.md", seeds["contract"])
    champ = b.dir / "champion"
    if not (champ / "rsz" / "src").exists():
        shutil.copytree(PATHS.rsz_snapshot, champ / "rsz", symlinks=True)
        write_json(champ / "champion.json", {"source": "original", "iteration": 0, "score_vs_baseline": 0.0,
                                             "aggregate_path": None, "updated": now_iso()})
    with use_box(b):
        kn = PATHS.knowledge
        kn.mkdir(parents=True, exist_ok=True)
        for name, key in (("rulebase.md", "rulebase"), ("directions.md", "directions")):
            if seeds.get(key) and (force or not (kn / name).exists()):
                write_text(kn / name, seeds[key])
        from ..knowledge.ledger import ensure_knowledge_files
        ensure_knowledge_files()
        graph_dir = ctx / "graph"
        try:
            from ..context.graph_context import cluster_markdown
            cluster_markdown(b.cluster)          # builds graph/ for this box's clusters.json
        except Exception as e:                    # Graphify output may be absent (e.g. on the server): copy instead
            graph_dir.mkdir(exist_ok=True)
            src = legacy / "graph" / f"{b.cluster}.md"
            if src.exists():
                shutil.copy2(src, graph_dir / src.name)
            log(f"{b.id}: graph slice copied from 09_agent_context ({type(e).__name__}: {e})")
