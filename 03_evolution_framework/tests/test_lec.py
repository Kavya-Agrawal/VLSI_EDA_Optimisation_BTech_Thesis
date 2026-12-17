"""LEC must be neither vacuous nor over-strict: a pure re-sizing is equivalent, a flipped gate is not.
Self-contained: tiny Liberty + netlists; needs yosys and yosys-abc on PATH (skipped otherwise)."""
import shutil
from pathlib import Path

import pytest

from rszevolve.eval.lec import check

LIB = """library(t) {
  cell(AND2_X1) { area: 1; pin(A1){direction: input;} pin(A2){direction: input;} pin(ZN){direction: output; function: "(A1&A2)";} }
  cell(AND2_X2) { area: 2; pin(A1){direction: input;} pin(A2){direction: input;} pin(ZN){direction: output; function: "(A1&A2)";} }
  cell(OR2_X1)  { area: 1; pin(A1){direction: input;} pin(A2){direction: input;} pin(ZN){direction: output; function: "(A1|A2)";} }
  cell(BUF_X1)  { area: 1; pin(A){direction: input;} pin(Z){direction: output; function: "A";} }
  cell(DFF_X1)  { area: 4; ff(IQ, IQN) { clocked_on: "CK"; next_state: "D"; }
                  pin(D){direction: input;} pin(CK){direction: input; clock: true;} pin(Q){direction: output; function: "IQ";} }
}
"""


def _net(gate: str, buffered: bool) -> str:
    mid = "BUF_X1 ub (.A(n1), .Z(n2));" if buffered else "assign n2 = n1;"
    return f"""module top(clk, a, b, q);
  input clk, a, b; output q; wire n1, n2;
  {gate} g (.A1(a), .A2(b), .ZN(n1));
  {mid}
  DFF_X1 r (.D(n2), .CK(clk), .Q(q));
endmodule
"""


@pytest.mark.skipif(not (shutil.which("yosys") and shutil.which("yosys-abc")), reason="yosys/abc not installed")
def test_lec_equivalent_and_bug(tmp_path: Path):
    lib = tmp_path / "t.lib"; lib.write_text(LIB)
    pre = tmp_path / "pre.v"; pre.write_text(_net("AND2_X1", False))
    ok = tmp_path / "ok.v"; ok.write_text(_net("AND2_X2", True))      # resize + buffer: equivalent
    bad = tmp_path / "bad.v"; bad.write_text(_net("OR2_X1", True))     # function changed: not equivalent
    assert check(pre, ok, [str(lib)], tmp_path / "w_ok").status == "equivalent"
    assert check(pre, bad, [str(lib)], tmp_path / "w_bad").status == "not_equivalent"
