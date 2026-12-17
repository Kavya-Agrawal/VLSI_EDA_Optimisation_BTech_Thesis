# Directions — B02_TARGETS

Promising directions (none tried yet):
- **Shared-driver ranking**: weight each driver by the number / total negative slack of violating paths through it
  (fanin-cone counting) and attack high-sharing drivers first.
- **Delay-share targeting**: order path drivers by how much of the path delay they contribute (load delay vs
  intrinsic delay, slew degradation) instead of path order.
- **Adaptive effort**: give endpoints with recoverable slack more passes and stop spending passes on endpoints whose
  slack stopped moving.
- **Near-critical inclusion**: include endpoints just above the margin that share cones with the worst ones, so fixes
  are not undone by the next-worst path.
