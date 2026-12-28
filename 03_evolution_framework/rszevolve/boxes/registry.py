"""Box registry, file ownership, and `use_box`: the switch that scopes the whole evolution loop to one box.

A box = (its own folders) + (knob overrides for its harness) + (its prompts) + (the source files it owns).
`use_box(box)` rebinds the PATHS singleton so the unchanged loop (orchestrator, ledger, planner, coder, evaluator,
candidate evaluation) reads and writes only that box's context / knowledge / champion / results / agent data:

    20_boxes/<ID>/context      <- PATHS.context      (dossier, file cards, graph slice, clusters.json, contract)
    20_boxes/<ID>/knowledge    <- PATHS.knowledge    (lessons, dead ends, ledger, iterations: private)
    20_boxes/<ID>/champion     <- PATHS.evolved      (champion.json, champion.patch, lineage.json)
    20_boxes/<ID>/champion/rsz <- PATHS.champion     (full rsz tree = original + this box's accepted changes)
    20_boxes/<ID>/{candidates,results,agent_data,baseline,val_hidden}

B01_SETUP has layout "legacy": its folders are the original 02/05/06/09/10/11 (nothing was moved)."""
from __future__ import annotations

import contextlib
import fnmatch
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

from .. import config
from ..config import PATHS, Knobs
from ..util import read_json, write_json

REBOUND = ("context", "knowledge", "agent_data", "candidates", "results", "evolved", "champion", "lineage",
           "baseline", "val_hidden", "prompts")
BOX_PROMPTS = Path(__file__).resolve().parent / "prompts"
_ACTIVE: list["Box"] = []


@dataclass
class Box:
    id: str
    name: str
    cluster: str
    status: str
    layout: str                       # "box" | "legacy"
    owned: list[str]
    owned_exclude: list[str] = field(default_factory=list)
    champion_tree: str | None = None   # legacy boxes: which tree is "the evolved version" (switch = 1)
    champion_label: str = ""
    knobs: dict[str, Any] = field(default_factory=dict)
    designs: list[str] | None = None   # training designs (None = tier A); filled by `box baseline`
    spec: dict[str, Any] = field(default_factory=dict)

    # ------------------------------------------------------------------ locations
    @property
    def dir(self) -> Path:
        return PATHS.boxes / self.id

    def paths(self) -> dict[str, Path]:
        """Where every rebound PATHS field points while this box is active."""
        if self.layout == "legacy":
            return {}
        d = self.dir
        prompts = d / "prompts" if (d / "prompts").is_dir() else BOX_PROMPTS
        return {"context": d / "context", "knowledge": d / "knowledge", "agent_data": d / "agent_data",
                "candidates": d / "candidates", "results": d / "results", "evolved": d / "champion",
                "champion": d / "champion" / "rsz", "lineage": d / "champion" / "lineage.json",
                "baseline": d / "baseline", "val_hidden": d / "val_hidden", "prompts": prompts}

    def champion_rsz(self) -> Path:
        """The tree whose owned files are this box's evolved version (used by compose for switch = 1)."""
        if self.layout == "legacy":
            return PATHS.root / self.champion_tree if self.champion_tree else PATHS.champion
        return self.dir / "champion" / "rsz"

    # ------------------------------------------------------------------ ownership
    def owns(self, rel: str) -> bool:
        """rel is relative to the rsz tree root, e.g. 'src/RepairHold.cc'. Only files under src/ can be owned."""
        if not rel.startswith("src/"):
            return False
        r = rel[len("src/"):]
        return (any(fnmatch.fnmatchcase(r, p) for p in self.owned)
                and not any(fnmatch.fnmatchcase(r, p) for p in self.owned_exclude))

    def owned_files(self, tree: Path) -> list[str]:
        src = tree / "src"
        return sorted(rel for p in src.rglob("*") if p.is_file()
                      and self.owns(rel := str(p.relative_to(tree))))

    # ------------------------------------------------------------------ design split (library-agnostic check)
    def design_pool(self) -> list[str]:
        """Designs the loop may use: tiers A + VAL. Tier TEST is never used in the loop (final held-out check)."""
        out: list[str] = []
        for t in ("A", "VAL"):
            try:
                out += [d for d in config.designs_for_tier(t) if d not in out]
            except SystemExit:
                pass
        return out

    def train_pool(self) -> list[str]:
        """Training candidates: designs of `train_pdks` (cross-library split) or tier A."""
        pdks = self.spec.get("train_pdks")
        return [d for d in self.design_pool() if d.split("/")[0] in pdks] if pdks else config.designs_for_tier("A")

    def val_pool(self) -> list[str]:
        """Hidden validation: designs of `val_pdks` (libraries never seen in training) or tier VAL."""
        pdks = self.spec.get("val_pdks")
        return [d for d in self.design_pool() if d.split("/")[0] in pdks] if pdks else config.designs_for_tier("VAL")

    def test_pool(self) -> list[str]:
        """Final held-out test (never in the loop): tier TEST, which spans all libraries incl. the validation one."""
        return config.designs_for_tier("TEST")

    def harness_knobs(self, base: Knobs | None = None) -> Knobs:
        k = base or Knobs.load()
        for key, val in self.knobs.items():
            if hasattr(k, key):
                setattr(k, key, val)
        return k

    def as_json(self) -> dict[str, Any]:
        return {**self.spec, "id": self.id, "name": self.name, "cluster": self.cluster, "status": self.status,
                "layout": self.layout, "owned": self.owned, "owned_exclude": self.owned_exclude,
                "champion_tree": self.champion_tree, "champion_label": self.champion_label, "knobs": self.knobs,
                "designs": self.designs}


# ---------------------------------------------------------------------- loading
def box_from_spec(spec: dict[str, Any]) -> Box:
    return Box(id=spec["id"], name=spec["name"], cluster=spec.get("cluster", spec["id"].lower()),
               status=spec.get("status", "not_started"), layout=spec.get("layout", "box"),
               owned=list(spec.get("owned", [])), owned_exclude=list(spec.get("owned_exclude", [])),
               champion_tree=spec.get("champion_tree"), champion_label=spec.get("champion_label", ""),
               knobs=dict(spec.get("knobs", {})), designs=spec.get("designs"), spec=dict(spec))


def load_registry() -> dict[str, Box]:
    """Boxes from 20_boxes/<ID>/box.json (after `box init`), else straight from defs.BOXES."""
    from .defs import BOXES
    out: dict[str, Box] = {}
    for spec in BOXES:
        p = PATHS.boxes / spec["id"] / "box.json"
        out[spec["id"]] = box_from_spec(read_json(p, {}) or spec)
    return out


def get_box(box_id: str) -> Box:
    reg = load_registry()
    key = next((k for k in reg if k == box_id or k.split("_", 1)[-1].lower() == box_id.lower()
                or k.lower() == box_id.lower()), None)
    if key is None:
        raise SystemExit(f"unknown box {box_id!r}; known: {', '.join(reg)}")
    return reg[key]


def save_box(box: Box) -> None:
    write_json(box.dir / "box.json", box.as_json())


def check_ownership(boxes: list[Box], tree: Path) -> dict[str, list[str]]:
    """Every file under tree/src owned by at most one box. Returns {file: [boxes]} for conflicts (empty = ok)."""
    conflicts: dict[str, list[str]] = {}
    for p in (tree / "src").rglob("*"):
        if not p.is_file():
            continue
        rel = str(p.relative_to(tree))
        owners = [b.id for b in boxes if b.owns(rel)]
        if len(owners) > 1:
            conflicts[rel] = owners
    return conflicts


# ---------------------------------------------------------------------- activation
def current_box() -> Box | None:
    return _ACTIVE[-1] if _ACTIVE else None


@contextlib.contextmanager
def use_box(box: Box) -> Iterator[Box]:
    """Scope PATHS (and the "BOX" tier) to `box` for the duration of the block; always restored afterwards."""
    saved = {name: getattr(PATHS, name) for name in REBOUND}
    import os
    saved_bin = os.environ.get("OPENROAD_EVOLVED")
    saved_src, saved_src_env = PATHS.openroad_src, os.environ.get("OPENROAD_SRC")
    saved_tier = config.TIER_OVERRIDES.get("BOX")
    saved_val = config.TIER_OVERRIDES.get("BOXVAL")
    try:
        for name, value in box.paths().items():
            setattr(PATHS, name, value)
        # each box builds and evaluates its own binary: box loops run in parallel and must never pick up
        # another box's candidate (they share one OpenROAD source tree and build directory)
        os.environ["OPENROAD_EVOLVED"] = str(PATHS.build / "bin" / f"openroad_evolved_{box.id}")
        # Own OpenROAD source tree per box (BOX_OPENROAD_SRC_ROOT/<BOX>/OpenROAD, marked .box_ready once built):
        # builds and unit tests of parallel box loops then never wait on each other. Otherwise: shared tree + lock.
        src_root = os.environ.get("BOX_OPENROAD_SRC_ROOT")
        own = Path(src_root).expanduser() / box.id / "OpenROAD" if src_root else None
        if own is not None and (own / ".box_ready").exists():
            PATHS.openroad_src = own
            os.environ["OPENROAD_SRC"] = str(own)
        if box.designs:
            config.TIER_OVERRIDES["BOX"] = list(box.designs)
        else:
            config.TIER_OVERRIDES.pop("BOX", None)
        config.TIER_OVERRIDES["BOXVAL"] = list(box.spec.get("val_designs") or box.val_pool())
        _ACTIVE.append(box)
        yield box
    finally:
        _ACTIVE.pop()
        for name, value in saved.items():
            setattr(PATHS, name, value)
        PATHS.openroad_src = saved_src
        if saved_src_env is None:
            os.environ.pop("OPENROAD_SRC", None)
        else:
            os.environ["OPENROAD_SRC"] = saved_src_env
        if saved_bin is None:
            os.environ.pop("OPENROAD_EVOLVED", None)
        else:
            os.environ["OPENROAD_EVOLVED"] = saved_bin
        for key, val in (("BOX", saved_tier), ("BOXVAL", saved_val)):
            if val is None:
                config.TIER_OVERRIDES.pop(key, None)
            else:
                config.TIER_OVERRIDES[key] = val


# ---------------------------------------------------------------------- agent scoping helpers
def agent_dirs(*extra: Path) -> list[Path]:
    """Directories an agent may read while a box is active: its own box, the shared outside view, the pristine
    rsz source. Without an active box: just the extras (legacy behaviour)."""
    b = current_box()
    if b is None or b.layout == "legacy":
        return list(extra)
    return [*extra, b.dir, PATHS.boxes / "_shared"]


def placeholders() -> dict[str, str]:
    """Box-specific prompt fields ({{BOX_*}}); empty strings for the legacy loop."""
    b = current_box()
    if b is None:
        return {}
    shared = PATHS.boxes / "_shared"
    def rd(p: Path, n: int = 20000) -> str:
        return p.read_text()[:n] if p.exists() else "(missing)"
    return {"BOX_ID": b.id, "BOX_NAME": b.name, "BOX_GOAL": b.spec.get("goal", ""),
            "BOX_OBJECTIVE": b.spec.get("objective", ""), "BOX_ENTRY": b.spec.get("entry", ""),
            "BOX_INPUTS": b.spec.get("inputs", ""), "BOX_OUTPUTS": b.spec.get("outputs", ""),
            "BOX_CALL_POINTS": "; ".join(b.spec.get("call_points", [])),
            "BOX_OWNED": ", ".join(f"src/{p}" for p in b.owned),
            "BOX_MD": rd(b.dir / "BOX.md"), "OUTSIDE_MAP": rd(shared / "RESIZER_MAP.md"),
            "GLOBAL_GOAL": rd(shared / "GLOBAL_GOAL.md", 6000),
            "OTHER_BOXES": rd(shared / "BOXES.md", 8000),
            "GRAPHIFY_GRAPH": str(PATHS.graphify / "rsz_focus" / "graphify-out" / "graph.json")}


def fill(prompt: str, values: dict[str, str]) -> str:
    for k, v in values.items():
        prompt = prompt.replace("{{" + k + "}}", v)
    return prompt


# ---------------------------------------------------------------------- ownership gate
def enforce_ownership(rsz_dir: Path, base_dir: Path, box: Box) -> list[str]:
    """Revert every change in rsz_dir (vs base_dir) to a file this box does not own. Returns the reverted paths.
    New files are removed, deleted files restored. HYPOTHESIS.md (agent notes in the tree root) is allowed."""
    import filecmp
    reverted: list[str] = []
    def rels(root: Path) -> set[str]:
        return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and not p.is_symlink()}
    cand, base = rels(rsz_dir), rels(base_dir)
    for rel in sorted(cand | base):
        if rel == "HYPOTHESIS.md" or box.owns(rel):
            continue
        c, b = rsz_dir / rel, base_dir / rel
        if rel in cand and rel not in base:
            c.unlink(); reverted.append(rel)
        elif rel in base and rel not in cand:
            c.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(b, c); reverted.append(rel)
        elif not filecmp.cmp(c, b, shallow=False):
            shutil.copy2(b, c); reverted.append(rel)
    return reverted
