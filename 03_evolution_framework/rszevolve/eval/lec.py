"""Formal logical-equivalence check (LEC) of a netlist before vs after repair_timing, for any design.

Method (scales to large designs; validated on ibex: stock repair proven in ~2 s, an injected AND->OR bug caught):
  1. Normalise each netlist separately with Yosys: read all Liberty files with cell functions, elaborate from the
     auto-detected top (flat or hierarchical netlists), flatten, async2sync. Separate runs avoid module-name clashes.
  2. Sequential miter joining the two designs at their top-level ports (registers need NOT be matched by name;
     repair renames nets around inserted buffers, clones gates, swaps pins).
  3. Registers -> global-clock FFs (`formalff -clk2ff` for single-clock designs, `clk2fflogic` otherwise),
     common zero initial state, AIGER export.
  4. ABC `dprove` (signal correspondence + induction + SAT): "equivalent", or a counterexample frame.

Status: equivalent | not_equivalent | unknown (prover limit/timeout) | unsupported (black-box cells) | error.
Caveat (documented): equivalence is checked from a common reset state with registers matched by behaviour;
clock-gating cells are modelled from their Liberty functions where available.
"""
from __future__ import annotations

import re
import shutil
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from ..util import log, run, write_json

import os as _os
# YOSYS_EXE (set on servers, e.g. ORFS' own yosys) first, then PATH, then Homebrew (macOS).
YOSYS = _os.environ.get("YOSYS_EXE") or shutil.which("yosys") or "/opt/homebrew/bin/yosys"
_abc_sibling = _os.path.join(_os.path.dirname(YOSYS), "yosys-abc")
ABC = (_abc_sibling if _os.path.exists(_abc_sibling) else None) or shutil.which("yosys-abc") or "/opt/homebrew/bin/yosys-abc"


@dataclass
class LecResult:
    status: str
    seconds: float
    detail: str = ""
    clocks: int = 0
    blackboxes: list[str] = field(default_factory=list)
    stats: str = ""

    @property
    def ok(self) -> bool:
        return self.status == "equivalent"

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def _q(p: Path | str) -> str:
    return '"' + str(p).replace('"', '\\"') + '"'


_LIB_KIND: dict[str, bool] = {}


def _functional_lib(lib: str) -> bool:
    """Can Yosys read this Liberty file as logic? Macro/SRAM libraries (bus pins, no functions) cannot."""
    if lib not in _LIB_KIND:
        r = run([YOSYS, "-q", "-p", f"read_liberty -ignore_miss_func {_q(lib)}"], timeout=300)
        _LIB_KIND[lib] = r.ok
    return _LIB_KIND[lib]


def _libs_cmds(libs: list[str]) -> str:
    # Functional models for standard-cell libraries, black-box declarations for everything (macros stay boxes).
    func = [l for l in libs if _functional_lib(l)]
    boxes = [l for l in libs if l not in func]
    return "\n".join([f"read_liberty -ignore_miss_func {_q(l)}" for l in func] +
                      [f"read_liberty -lib {_q(l)}" for l in boxes])


def _scan_rtlil(il: Path, top: str) -> tuple[list[str], int]:
    """Black-box cell types (non-internal cells left after flatten) and number of distinct FF clock signals."""
    blackboxes: set[str] = set()
    clocks: set[str] = set()
    inputs: set[str] = set()
    in_top = False
    cell_type = None
    for line in il.open():
        if line.startswith("module "):
            in_top = line.split()[1].lstrip("\\") == top
            continue
        if not in_top:
            continue
        st = line.split("#", 1)[0].strip()   # newer Yosys appends "# readable name" comments
        if st.startswith("wire ") and " input " in f" {st} ":
            inputs.add(st.split()[-1])
        if st.startswith("cell "):
            cell_type = st.split()[1]
            if not cell_type.startswith("$"):
                blackboxes.add(cell_type.lstrip("\\"))
        elif st.startswith("connect \\C ") and cell_type and ("DFF" in cell_type or cell_type.startswith("$_FF")):
            clocks.add(st[len("connect \\C "):])
        elif st == "end":
            cell_type = None
    primary = {c for c in clocks if c.split("[")[0].split()[0] in inputs}
    return sorted(blackboxes), (len(primary) if primary else len(clocks))


def _normalise(netlist: Path, name: str, libs: list[str], work: Path, timeout: int) -> tuple[bool, str, int, list[str]]:
    il = work / f"{name}.il"
    script = work / f"norm_{name}.ys"
    script.write_text(f"""{_libs_cmds(libs)}
read_verilog {_q(netlist)}
hierarchy -check -auto-top
rename -top {name}
flatten
# Remaining instances are black boxes (macros): cut them, i.e. their pins become top-level ports named after the
# instance, so the miter shares macro outputs and compares macro inputs in both netlists.
expose -evert t:* t:$* %d
async2sync
dffunmap
opt_clean
write_rtlil {_q(il)}
""")
    r = run([YOSYS, "-q", "-s", script], timeout=timeout, log_file=work / f"norm_{name}.log")
    if not r.ok or not il.exists():
        tail = [l for l in r.stdout.splitlines() if "ERROR" in l][-1:] or [r.stdout[-300:]]
        return False, tail[0], 0, []
    blackboxes, clocks = _scan_rtlil(il, name)
    return True, "", clocks, blackboxes


def check(pre_v: Path, post_v: Path, libs: list[str], work: Path, *, timeout: int = 1800) -> LecResult:
    t0 = time.time()
    work.mkdir(parents=True, exist_ok=True)
    for f in (pre_v, post_v):
        if not Path(f).exists():
            return LecResult("error", 0.0, f"missing netlist {f}")
    ok_g, err_g, clk_g, bb_g = _normalise(pre_v, "gold", libs, work, timeout)
    ok_r, err_r, clk_r, bb_r = _normalise(post_v, "gate", libs, work, timeout)
    if not (ok_g and ok_r):
        return LecResult("error", time.time() - t0, f"normalisation failed: {err_g or err_r}")
    bbs = sorted(set(bb_g) | set(bb_r))
    if bbs:
        # expose -evert should have removed every black-box instance; anything left cannot be modelled.
        res = LecResult("unsupported", time.time() - t0, f"black-box cells could not be cut: {', '.join(bbs[:8])}",
                        max(clk_g, clk_r), bbs)
        write_json(work / "lec.json", res.as_dict()); return res
    clocks = max(clk_g, clk_r)
    # Gated clocks derive from a primary clock and repair_timing never edits the (ideal, pre-CTS) clock network,
    # so only primary-input clocks count. Caveat: clock-gate enable logic is abstracted away by -clk2ff.
    clock_pass = "formalff -clk2ff" if clocks <= 1 else "clk2fflogic"
    aig = work / "miter.aig"
    script = work / "miter.ys"
    script.write_text(f"""read_rtlil {_q(work / 'gold.il')}
read_rtlil {_q(work / 'gate.il')}
miter -equiv -flatten gold gate miter
hierarchy -top miter
dffunmap
{clock_pass}
techmap
opt -fast
setundef -init -zero
opt_clean
aigmap
write_aiger {_q(aig)}
""")
    r = run([YOSYS, "-q", "-s", script], timeout=timeout, log_file=work / "miter.log")
    if (not r.ok or not aig.exists()) and clock_pass == "clk2fflogic":
        res = LecResult("unknown", time.time() - t0, f"multi-clock design ({clocks} primary clocks): clk2fflogic miter failed", clocks)
        write_json(work / "lec.json", res.as_dict()); return res
    if not r.ok or not aig.exists():
        res = LecResult("error", time.time() - t0, "miter construction failed: " + (r.stdout[-300:] if r.stdout else ""), clocks)
        write_json(work / "lec.json", res.as_dict()); return res
    # ABC's command parser does not handle spaces in paths: run in the work dir with a relative name.
    a = run([ABC, "-c", f"read_aiger {aig.name}; print_stats; dprove"], cwd=work, timeout=timeout, log_file=work / "abc.log")
    out = a.stdout
    stats = next((l.strip() for l in out.splitlines() if "i/o =" in l), "")
    stats = re.sub(r"\x1b\[[0-9;]*m", "", stats)
    empty = bool(re.search(r"lat =\s+0\s+and =\s+0\b", stats))
    if a.timed_out:
        status, detail = "unknown", f"ABC timeout after {timeout}s"
    elif empty:
        # An empty miter means the comparison logic vanished (e.g. registers dropped on export): never a proof.
        status, detail = "unknown", "empty miter (0 latches, 0 gates): check is vacuous, investigate"
    elif "Networks are equivalent" in out or "UNSATISFIABLE" in out:
        status, detail = "equivalent", "proven by ABC dprove"
    elif "not equivalent" in out.lower() or "was asserted in frame" in out:
        m = re.search(r"asserted in frame (\d+)", out)
        status, detail = "not_equivalent", f"counterexample at frame {m.group(1) if m else '?'}"
    else:
        status, detail = "unknown", (out.strip().splitlines() or ["no verdict"])[-1][:200]
    res = LecResult(status, time.time() - t0, detail, clocks, [], stats)
    write_json(work / "lec.json", res.as_dict())
    log(f"LEC {pre_v.parent.name}: {status} ({detail}) in {res.seconds:.1f}s; clocks={clocks}; {stats}")
    return res
