# Rulebase — B04_DRV (self-evolving)

## Safety [fixed]
- Edit only `src/RepairDesign.cc/.hh` and `src/PreChecks.cc/.hh`. Other edits are reverted automatically.
- Every max slew / max capacitance / max fanout violation the stock algorithm fixes must still be fixed (gate).
- Only buffer insertion/removal and driver resizing: the netlist function must stay identical.
- Deterministic; placement legalizable; clock nets keep their special handling (no resizing clock-tree gates).

## Method
- The lever: WHERE repeaters go, WHICH buffer/driver sizes are chosen, and how slew/cap targets are budgeted along a
  net, so the electrically legal netlist is also the best starting point for timing repair.
- Prefer decisions driven by measured slack/criticality of the net's sinks over purely electrical rules.
