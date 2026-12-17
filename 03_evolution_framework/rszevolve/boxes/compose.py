"""Switch vector -> one rsz tree -> one OpenROAD binary.

    switches = {"B01_SETUP": 1, "B03_HOLD": 0, ...}     (missing boxes = 0 = original OpenROAD code)

compose() starts from the pristine snapshot (01_openroad_original/rsz_snapshot) and, for every box switched to 1,
copies in the files that box OWNS from its champion tree (only those that differ from the snapshot). Ownership is
exclusive, so the overlays never collide. The tree lands in build/compose/<hash>/rsz with MANIFEST.json; the
binary is cached as build/bin/openroad_cfg_<hash> so each configuration is built once."""
from __future__ import annotations

import filecmp
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from ..config import PATHS, Knobs
from ..util import log, now_iso, read_json, write_json
from .registry import Box, check_ownership, load_registry


def parse_switches(text: str | dict[str, int] | None) -> dict[str, int]:
    """'B01_SETUP=1,HOLD=1' | named vector from 20_boxes/SWITCHES.json | dict. Unknown boxes are an error."""
    reg = load_registry()
    if text is None or text == "":
        return {k: 0 for k in reg}
    if isinstance(text, dict):
        raw = text
    else:
        named = (read_json(PATHS.boxes / "SWITCHES.json", {}) or {}).get("vectors", {})
        if text in named:
            raw = named[text]
        else:
            raw = {}
            for part in str(text).replace(" ", "").split(","):
                if part:
                    k, _, v = part.partition("=")
                    raw[k] = int(v or 1)
    out = {k: 0 for k in reg}
    for k, v in raw.items():
        match = next((bid for bid in reg if bid == k or bid.lower() == k.lower() or bid.split("_", 1)[-1].lower() == k.lower()), None)
        if match is None:
            raise SystemExit(f"unknown box in switch vector: {k!r}; known: {', '.join(reg)}")
        out[match] = 1 if int(v) else 0
    return out


def _overlay_files(box: Box) -> dict[str, Path]:
    """rel path -> source file in the box champion tree, for owned files that differ from the snapshot."""
    tree = box.champion_rsz()
    if not (tree / "src").is_dir():
        log(f"{box.id}: no champion yet ({tree} missing): switch=1 falls back to the original code")
        return {}
    snap = PATHS.rsz_snapshot
    out: dict[str, Path] = {}
    for rel in box.owned_files(tree):
        s = snap / rel
        if not s.exists() or not filecmp.cmp(tree / rel, s, shallow=False):
            out[rel] = tree / rel
    return out


def config_hash(switches: dict[str, int]) -> tuple[str, dict[str, Any]]:
    reg = load_registry()
    h = hashlib.sha256()
    detail: dict[str, Any] = {}
    for bid in sorted(switches):
        if not switches[bid]:
            continue
        files = _overlay_files(reg[bid])
        detail[bid] = {rel: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for rel, p in sorted(files.items())}
        h.update(json.dumps({bid: detail[bid]}, sort_keys=True).encode())
    return (h.hexdigest()[:12] if detail else "stock"), detail


def compose(switches: dict[str, int], *, dest_root: Path | None = None) -> Path:
    reg = load_registry()
    on = [reg[b] for b, v in switches.items() if v]
    conflicts = check_ownership(list(reg.values()), PATHS.rsz_snapshot)
    if conflicts:
        raise SystemExit(f"box ownership overlaps: {conflicts}")
    digest, detail = config_hash(switches)
    root = (dest_root or PATHS.build / "compose") / digest
    tree = root / "rsz"
    if tree.exists():
        shutil.rmtree(tree)
    root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(PATHS.rsz_snapshot, tree, symlinks=True)
    for box in on:
        for rel, src in _overlay_files(box).items():
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, tree / rel)
    manifest = {"hash": digest, "switches": switches, "overlays": detail,
                "champions": {b.id: (b.champion_label or str(b.champion_rsz())) for b in on}, "when": now_iso()}
    write_json(root / "MANIFEST.json", manifest)
    log(f"compose {digest}: " + (", ".join(f"{b.id}({len(detail[b.id])} files)" for b in on) or "all boxes at 0 (stock)"))
    return tree


def binary_for(switches: dict[str, int], knobs: Knobs, *, rebuild: bool = False) -> Path:
    """Build (once) and return the OpenROAD binary of this switch vector."""
    digest, _ = config_hash(switches)
    out = PATHS.build / "bin" / f"openroad_cfg_{digest}"
    if out.exists() and not rebuild:
        return out
    from ..eval.build import build_candidate
    tree = compose(switches)
    res = build_candidate(tree, knobs, tag=f"cfg_{digest}")
    if not res.ok:
        raise SystemExit(f"build of configuration {digest} failed:\n{res.diagnostics()}")
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.chmod(0o755); out.unlink()
    shutil.copy2(res.binary, out)
    write_json(out.with_suffix(".json"), {"hash": digest, "switches": switches, "built": now_iso()})
    log(f"configuration {digest} -> {out}")
    return out
