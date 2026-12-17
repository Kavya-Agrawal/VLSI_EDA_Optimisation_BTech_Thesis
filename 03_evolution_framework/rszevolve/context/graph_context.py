"""Deterministic Graphify context per cluster (no LLM).

For every cluster in 09_agent_context/clusters.json, read the rsz-focused Graphify graph and write
09_agent_context/graph/<cluster>.md with:
  - the graph communities that the cluster's code lives in (size, representative symbols)
  - outside symbols the cluster depends on most (calls/references/inherits), with their files
  - outside code that calls into the cluster (who is affected by a change)
  - sibling symbols in the same communities that live in OTHER clusters (cross-cluster coupling)
A short summary per cluster is also returned for the planner prompt.

Run: `python -m rszevolve graph-context` (also called automatically by the planner/coder when missing or stale).
"""
from __future__ import annotations

import collections
from pathlib import Path
from typing import Any

from ..config import PATHS
from ..util import log, read_json, write_text

GRAPH = PATHS.graphify / "rsz_focus" / "graphify-out" / "graph.json"


def _out():
    """Resolved at call time so an active box (boxes.registry.use_box) gets its own graph slice."""
    return PATHS.context / "graph"


DEP_RELS = {"calls", "references", "inherits", "method"}


def _rsz_rel(source_file: str | None) -> str | None:
    """'rsz/src/move/SizeUpGenerator.cc' -> 'move/SizeUpGenerator.cc' (cluster file naming)."""
    if not source_file or not source_file.startswith("rsz/src/"):
        return None
    return source_file[len("rsz/src/"):]


def _short(label: str) -> str:
    return label if len(label) <= 70 else label[:67] + "..."


def build(top: int = 25) -> dict[str, str]:
    g = read_json(GRAPH, {}) or {}
    if not g:
        log("graph-context: graph.json missing (run make graphify)"); return {}
    clusters = {k: v for k, v in ((read_json(PATHS.context / "clusters.json", {}) or {}).get("clusters", {})).items() if not k.startswith("_")}
    nodes = {n["id"]: n for n in g["nodes"]}
    edges = g.get("edges") or g.get("links") or []
    # source file of each node (nodes carry it; edges carry it for their source when the node does not)
    node_file: dict[str, str] = {nid: n.get("source_file") for nid, n in nodes.items() if n.get("source_file")}
    for e in edges:
        if e.get("source_file") and e["source"] not in node_file:
            node_file[e["source"]] = e["source_file"]
    file_cluster: dict[str, str] = {}
    for cname, c in clusters.items():
        for f in c.get("editable", []):
            file_cluster[f] = cname
    def cluster_of(nid: str) -> str | None:
        return file_cluster.get(_rsz_rel(node_file.get(nid)) or "")
    comm_members: dict[int, list[str]] = collections.defaultdict(list)
    for nid, n in nodes.items():
        if n.get("community") is not None:
            comm_members[int(n["community"])].append(nid)

    _out().mkdir(parents=True, exist_ok=True)
    summaries: dict[str, str] = {}
    for cname, c in clusters.items():
        mine = {nid for nid in nodes if cluster_of(nid) == cname}
        if not mine:
            continue
        comms = collections.Counter(int(nodes[n]["community"]) for n in mine if nodes[n].get("community") is not None)
        deps: collections.Counter = collections.Counter()
        dep_rel: dict[str, set[str]] = collections.defaultdict(set)
        callers: collections.Counter = collections.Counter()
        for e in edges:
            rel = e.get("relation")
            if rel not in DEP_RELS:
                continue
            s, t = e["source"], e["target"]
            if s in mine and t not in mine and t in nodes and node_file.get(t):  # project symbols only
                deps[t] += 1; dep_rel[t].add(rel)
            elif t in mine and s not in mine and s in nodes:
                callers[s] += 1
        lines = [f"# Graph context for cluster `{cname}`", "",
                 f"Generated from Graphify (`{GRAPH.relative_to(PATHS.root)}`): {len(mine)} symbols of this cluster, "
                 f"{len(comms)} communities. Query more with `graphify explain \"<symbol>\" --graph \"{GRAPH}\"`.", "",
                 "## Communities this cluster lives in", "",
                 "| community | cluster symbols | community size | other clusters in it | representative symbols |", "|---|---|---|---|---|"]
        for cid, cnt in comms.most_common(10):
            members = comm_members.get(cid, [])
            others = collections.Counter(cluster_of(m) for m in members if cluster_of(m) not in (None, cname))
            reps = ", ".join(_short(nodes[m]["label"]) for m in sorted(members, key=lambda m: -sum(1 for _ in [m]))[:5])
            lines.append(f"| {cid} | {cnt} | {len(members)} | {', '.join(f'{k}({v})' for k, v in others.most_common(3)) or '-'} | {reps} |")
        lines += ["", "## Outside symbols this cluster depends on most", "", "| symbol | file | relations | edges |", "|---|---|---|---|"]
        for t, cnt in deps.most_common(top):
            lines.append(f"| `{_short(nodes[t]['label'])}` | {node_file.get(t, '?')} | {', '.join(sorted(dep_rel[t]))} | {cnt} |")
        lines += ["", "## Outside code that depends on this cluster (affected by a change here)", "", "| symbol | file | edges |", "|---|---|---|"]
        for s_, cnt in callers.most_common(15):
            lines.append(f"| `{_short(nodes[s_]['label'])}` | {node_file.get(s_, '?')} | {cnt} |")
        write_text(_out() / f"{cname}.md", "\n".join(lines) + "\n")
        top_deps = ", ".join(_short(nodes[t]["label"]).split("(")[0] for t, _ in deps.most_common(6))
        cross = collections.Counter()
        for cid, _ in comms.most_common(5):
            for m in comm_members.get(cid, []):
                oc = cluster_of(m)
                if oc and oc != cname:
                    cross[oc] += 1
        summaries[cname] = (f"{len(mine)} symbols in {len(comms)} graph communities (main: {', '.join(str(k) for k, _ in comms.most_common(3))}); "
                            f"leans on {top_deps}; shares communities with {', '.join(f'{k}' for k, _ in cross.most_common(3)) or 'no other cluster'}")
    write_text(_out() / "SUMMARY.md", "# Graph summary per cluster\n\n" + "\n".join(f"- **{k}**: {v}" for k, v in summaries.items()) + "\n")
    log(f"graph-context: wrote {len(summaries)} cluster files to {_out().relative_to(PATHS.root)}")
    return summaries


def ensure() -> dict[str, str]:
    """Rebuild when graph or clusters are newer than the outputs; return per-cluster summaries."""
    summ = _out() / "SUMMARY.md"
    srcs = [GRAPH, PATHS.context / "clusters.json"]
    if summ.exists() and all(not s.exists() or s.stat().st_mtime <= summ.stat().st_mtime for s in srcs):
        out = {}
        for line in summ.read_text().splitlines():
            if line.startswith("- **"):
                k, v = line[4:].split("**: ", 1)
                out[k] = v
        return out
    return build()


def cluster_markdown(cluster: str) -> str:
    ensure()
    p = _out() / f"{cluster}.md"
    return p.read_text() if p.exists() else "(no graph context for this cluster)"
