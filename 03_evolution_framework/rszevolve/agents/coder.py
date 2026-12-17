"""Coding sub-agent dispatcher: one cluster-scoped Claude session that edits a candidate rsz tree.

The candidate tree is a copy of the champion under 02_openroad_evolved/candidates/<iter>_<id>/rsz. The agent's cwd
is that tree; its context pack (dossier, cards, eval contract) is inlined into the prompt and also reachable via
--add-dir. Compile errors come back through `fix()` which resumes the same session."""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..config import PATHS, Knobs
from ..util import log, read_json, write_text
from ..boxes.registry import agent_dirs, current_box, enforce_ownership, fill, placeholders
from .claude_runner import EDIT_TOOLS, AgentCall, extract_json_block, run_agent
from .planner import Hypothesis


@dataclass
class CodeResult:
    rsz_dir: Path
    session_id: str | None
    files_changed: list[str]
    summary: str
    patch: str
    raw: dict[str, Any]


def _graph_md(cluster: str) -> str:
    try:
        from ..context.graph_context import cluster_markdown
        return cluster_markdown(cluster)[:12000]
    except Exception as e:  # graph context is advisory; never block coding on it
        return f"(graph context unavailable: {e})"


def new_candidate_dir(iteration: int, cluster: str) -> Path:
    cand = PATHS.candidates / f"{iteration:04d}_{cluster}"
    if cand.exists():
        shutil.rmtree(cand)
    cand.mkdir(parents=True)
    # OpenROAD's rsz tests contain relative symlinks whose targets live outside
    # this isolated snapshot. Preserve the links instead of dereferencing them.
    shutil.copytree(PATHS.champion, cand / "rsz", symlinks=True)
    return cand


def _cluster_pack(cluster: str) -> tuple[dict[str, Any], str, str, str]:
    clusters = (read_json(PATHS.context / "clusters.json", {}) or {}).get("clusters", {})
    c = clusters.get(cluster, {"editable": [], "readonly_context": []})
    dossier_p = PATHS.context / "algorithms" / f"{cluster}.md"
    dossier = dossier_p.read_text() if dossier_p.exists() else "(dossier not generated yet; read the sources and 00_BIG_PICTURE.md)"
    contract_p = PATHS.context / "EVAL_CONTRACT.md"
    contract = contract_p.read_text() if contract_p.exists() else ""
    return c, dossier, contract, "\n".join(f"- src/{e}" for e in c.get("editable", []))


def box_gate(cand_rsz: Path) -> list[str]:
    """While a box is active: revert edits to files the box does not own (the base tree is the box champion)."""
    box = current_box()
    if box is None:
        return []
    reverted = enforce_ownership(cand_rsz, PATHS.champion, box)
    if reverted:
        log(f"ownership gate ({box.id}): reverted {len(reverted)} out-of-box edit(s): {', '.join(reverted[:8])}")
        write_text(cand_rsz.parent / "ownership_reverted.txt", "\n".join(reverted) + "\n")
    return reverted


def make_patch(cand_rsz: Path) -> str:
    # BSD diff reports dangling symlinks as "unknown type" on stdout, which
    # looks like a non-empty patch. Git's no-index diff compares link objects
    # correctly and uses the usual 0=same, 1=different return codes.
    res = subprocess.run(["git", "diff", "--no-index", "--", str(PATHS.champion), str(cand_rsz)],
                         capture_output=True, text=True)
    if res.returncode not in (0, 1):
        raise RuntimeError(f"candidate diff failed: {(res.stderr or res.stdout)[-1000:]}")
    return res.stdout


def load_checkpoint(iteration: int, h: Hypothesis, *, log_dir: Path) -> CodeResult | None:
    """Load a coder result that finished before its parent terminal/process died."""
    rsz = PATHS.candidates / f"{iteration:04d}_{h.cluster}" / "rsz"
    raw_paths = [log_dir / "coder.raw.json"]
    raw_paths.extend(sorted(log_dir.glob("coder.*.raw.json"), key=lambda path: path.stat().st_mtime, reverse=True))
    raw = next((candidate for path in raw_paths
                if (candidate := (read_json(path, {}) or {}))
                and not candidate.get("is_error") and str(candidate.get("result") or "").strip()), {})
    if not rsz.is_dir() or not raw:
        return None
    patch = make_patch(rsz)
    # HYPOTHESIS.md alone is metadata, not a completed coding checkpoint. Confirm that at least one claimed
    # source file is actually present in the diff before trusting a provider-specific result from an older run.
    claimed = [str(f) for f in js.get("files_changed", [])] if (js := extract_json_block(str(raw.get("result") or ""))) else []
    if not patch.strip() or not any(f"/rsz/{path}" in patch for path in claimed):
        return None
    js = js or {}
    changed = [str(f) for f in js.get("files_changed", [])]
    if not changed:
        changed = sorted({line.split()[1] for line in patch.splitlines()
                          if line.startswith("+++ ") and "/dev/null" not in line})
    write_text(rsz.parent / "candidate.patch", patch)
    if not (rsz / "HYPOTHESIS.md").exists():
        write_text(rsz / "HYPOTHESIS.md", f"# {h.title}\n\n{h.hypothesis}\n")
    shutil.copy2(rsz / "HYPOTHESIS.md", rsz.parent / "HYPOTHESIS.md")
    log(f"coder: recovered completed checkpoint with {len(changed)} files changed")
    return CodeResult(rsz, raw.get("session_id"), changed, str(js.get("summary", "")), patch, raw)


def code(iteration: int, h: Hypothesis, knobs: Knobs, *, log_dir: Path, budget_cap_usd: float | None = None) -> CodeResult:
    cand = new_candidate_dir(iteration, h.cluster)
    rsz = cand / "rsz"
    c, dossier, contract, editable = _cluster_pack(h.cluster)
    prompt = (PATHS.prompts / "coder.md").read_text()
    for k, v in {"GRAPH": _graph_md(h.cluster), "CLUSTER": h.cluster, "HYPOTHESIS": f"**{h.title}**\n\n{h.hypothesis}\n\nSuggested files: {', '.join(h.files)}\nSuccess criteria: {h.success_criteria}\nRisk: {h.risk}",
                 "DOSSIER": dossier[:60000], "EDITABLE": editable, "READONLY": ", ".join(c.get("readonly_context", [])), "EVAL_CONTRACT": contract}.items():
        prompt = prompt.replace("{{" + k + "}}", v)
    prompt = fill(prompt, placeholders())
    call = AgentCall(role=f"coder:{h.cluster}", prompt=prompt, cwd=rsz, model=knobs.coder_model, max_turns=knobs.coder_max_turns,
                     allowed_tools=list(EDIT_TOOLS), add_dirs=agent_dirs(PATHS.context, PATHS.original), max_budget_usd=budget_cap_usd,
                     bash_allow=["Bash(grep *)", "Bash(rg *)", "Bash(ls *)", "Bash(cat *)", "Bash(head *)", "Bash(wc *)", "Bash(diff *)", "Bash(graphify *)"])
    res = run_agent(call, log_dir=log_dir, tag="coder")
    js = extract_json_block(res.text) or {}
    box_gate(rsz)
    patch = make_patch(rsz)
    write_text(cand / "candidate.patch", patch)
    if not (rsz / "HYPOTHESIS.md").exists():
        write_text(rsz / "HYPOTHESIS.md", f"# {h.title}\n\n{h.hypothesis}\n\n(agent did not write HYPOTHESIS.md; planner text used)\n")
    shutil.copy2(rsz / "HYPOTHESIS.md", cand / "HYPOTHESIS.md")
    changed = [str(f) for f in js.get("files_changed", [])] or sorted({l.split()[1] for l in patch.splitlines() if l.startswith("+++ ") and "/dev/null" not in l})
    log(f"coder: {len(changed)} files changed, patch {len(patch.splitlines())} lines")
    return CodeResult(rsz, res.session_id, changed, str(js.get("summary", "")), patch, res.raw)


def fix(cr: CodeResult, diagnostics: str, knobs: Knobs, *, log_dir: Path, attempt: int) -> CodeResult:
    prompt = fill((PATHS.prompts / "coder_fix.md").read_text().replace("{{DIAGNOSTICS}}", diagnostics[:20000]), placeholders())
    call = AgentCall(role="coder:fix", prompt=prompt, cwd=cr.rsz_dir, model=knobs.coder_model, max_turns=max(20, knobs.coder_max_turns // 2),
                     allowed_tools=list(EDIT_TOOLS), add_dirs=agent_dirs(PATHS.context, PATHS.original), resume_session=cr.session_id,
                     bash_allow=["Bash(grep *)", "Bash(rg *)", "Bash(ls *)", "Bash(cat *)", "Bash(head *)", "Bash(diff *)"])
    res = run_agent(call, log_dir=log_dir, tag=f"coder_fix{attempt}")
    if not res.ok and cr.session_id:
        # resume can fail if the session was not persisted; retry fresh with the same prompt + hypothesis context
        call.resume_session = None
        call.prompt = "You are fixing a failed build of the candidate rsz tree in your cwd (see HYPOTHESIS.md).\n\n" + prompt
        res = run_agent(call, log_dir=log_dir, tag=f"coder_fix{attempt}_fresh")
    js = extract_json_block(res.text) or {}
    box_gate(cr.rsz_dir)
    patch = make_patch(cr.rsz_dir)
    write_text(cr.rsz_dir.parent / "candidate.patch", patch)
    return CodeResult(cr.rsz_dir, res.session_id or cr.session_id, [str(f) for f in js.get("files_changed", [])] or cr.files_changed,
                      str(js.get("summary", cr.summary)), patch, res.raw)


def fix_applicability(cr: CodeResult, counters_txt: str, knobs: Knobs, *, log_dir: Path) -> CodeResult:
    """One cheap round (fix-role provider order, Codex first) to make an inapplicable mechanism actually act."""
    diag = (PATHS.prompts / "coder_applicability.md").read_text().replace("{{COUNTERS}}", counters_txt[:6000])
    return fix(cr, diag, knobs, log_dir=log_dir, attempt=90)
