# Directions — B04_DRV

- **Timing-aware repeater placement**: when splitting long wires / high-fanout nets, isolate critical sinks on the
  short branch and put non-critical sinks behind buffers (load isolation by slack).
- **Driver sizing before buffering**: upsize a weak driver when that fixes slew/cap with less area than a buffer
  chain, using the delay-per-area of the available cells.
- **Slew-target budgeting**: give critical nets tighter slew targets and relax non-critical ones instead of one
  global margin.
- **Fewer buffers on non-critical nets**: the score charges the area repair_design adds.
