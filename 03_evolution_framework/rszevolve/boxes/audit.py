"""Soft isolation audit: did a box's agents look inside another box's private material?

Claude agents can only read their cwd and --add-dir folders (own box + _shared + pristine sources), but the fallback
providers (Codex, Antigravity) can read the whole disk. After each iteration we scan that iteration's agent
transcripts and command files for paths of foreign private folders. A hit is recorded (leak_audit.json + one line in
the box ledger) as a WARNING only; it never rejects a candidate. The box's own focus is what matters."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..config import PATHS
from ..util import now_iso, write_json
from .registry import Box, load_registry

PRIVATE = ("knowledge", "agent_data", "results", "candidates", "context", "baseline", "val_hidden")
# the legacy SETUP box keeps its private material in the original numbered folders
LEGACY_PRIVATE = ("10_agent_knowledge", "11_agent_data", "06_evolved_results", "09_agent_context", "02_openroad_evolved/candidates")


def foreign_markers(box: Box) -> dict[str, str]:
    """marker substring -> owner, for every private folder that is NOT this box's."""
    out: dict[str, str] = {}
    for other in load_registry().values():
        if other.id == box.id:
            continue
        if other.layout == "legacy":
            for name in LEGACY_PRIVATE:
                out[str(PATHS.root / name)] = other.id
                out[f"/{name}/"] = other.id
        else:
            for name in PRIVATE:
                out[str(PATHS.boxes / other.id / name)] = other.id
                out[f"20_boxes/{other.id}/{name}"] = other.id
    return out


def audit_iteration(box: Box, log_dir: Path) -> dict[str, Any]:
    markers = foreign_markers(box)
    hits: list[dict[str, Any]] = []
    for f in sorted(log_dir.glob("*")):
        if f.suffix not in (".json", ".cmd", ".jsonl", ".txt", ".md") or not f.is_file():
            continue
        if f.name.endswith(".prompt.md") or f.name == "leak_audit.json":
            continue   # prompts are written by us; only what the agents did matters
        try:
            text = f.read_text(errors="replace")
        except OSError:
            continue
        for marker, owner in markers.items():
            n = text.count(marker)
            if n:
                hits.append({"file": f.name, "marker": marker, "owner": owner, "count": n})
    res = {"box": box.id, "clean": not hits, "hits": hits, "when": now_iso(),
           "note": "soft audit: warnings only, never used to reject a candidate"}
    write_json(log_dir / "leak_audit.json", res)
    return res
