# Directions — B03_HOLD

Starting point (iteration 1): stock RepairHold fixes hold violations endpoint by endpoint, worst first, inserting
the hold buffer chosen by delay/area along the fast path with a setup-slack guard. Promising directions:
- **Shared-point buffering**: choose insertion points that cover many violating endpoints (common fan-in of the fast
  paths) instead of one buffer per endpoint.
- **Setup-aware placement of delay**: put delay where setup slack is largest along the path, not at a fixed point.
- **Buffer selection by delay-per-area**: pick the cell (or resize instead of insert) that gives the needed delay
  with least area / least setup impact; consider resizing a driver down when it has hold-critical fanout only.
- **Global budgeting**: compute the hold deficit per endpoint first, then solve a covering problem over candidate
  insertion points before inserting anything.
