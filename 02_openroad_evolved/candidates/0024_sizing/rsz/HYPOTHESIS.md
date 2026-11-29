# Hypothesis: Lagrangian (TILOS) sensitivity batch sizing as a fourth ILS move

## Problem
After champion recovery, reclaim and shield, residual WNS sits on deep FA/HA/OAI chains where single-cell greedy
bottleneck upsizing is blocked by load on upstream stages that cannot be upsized.

## Current heuristic
`SetupLegacyPolicy.cc:runTnsRecovery` (greedy `run_greedy`, `reclaimSlack`, `shieldTolerantLoads`) sizes one driver at
a time via `tryRepairTarget`.

## New approach
`SetupLegacyPolicy::lagrangianSizing`, run after shielding, with the ratcheted champion-anchored WNS floor:
- Endpoint prices `exp(-(slack-WNS)/tau)`, `tau = 0.1*|WNS|`, propagated to every driver on the worst paths of
  violating endpoints (top 400).
- Per path driver, best stronger equivalent cell by gain = (price_self * dR * C_load - sum price_up * R_up * dCin) / dArea
  (own-arc gain minus price-weighted upstream input-cap penalty; side loads on the same net are covered by the
  upstream driver's price).
- Non-conflicting top-k batches (k=32, halving on rejection, no two cells sharing a net), applied through
  `replaceCell` in a journal; real STA decides.
- Accept only if WNS >= floor, no endpoint within 3 ps of WNS worsens, no endpoint in [0,+50 ps) goes negative,
  price-weighted slack sum decreases and TNS improves. Prices/candidates are rebuilt after every commit.
  Cap 150 STA evaluations; unchanged greedy re-run after any commit.

## Why WNS/TNS should improve
Joint upsizing of chain stages with the upstream cap penalty priced in escapes single-cell traps; guards prevent
the critical-set trade seen on JPEG.

## What to look for in the path report
Fewer FA/HA/OAI stages with high load-induced delay; upsized cells along the worst chain; no new negative
endpoints near the zero-slack boundary.

## Risks
Per-endpoint guard may reject every batch on some designs (zero gain); extra STA calls (bounded to 150);
small area growth.

## Files changed
- `src/policy/SetupLegacyPolicy.cc`: `lagrangianSizing`, call site in `runTnsRecovery`, `RSZ_EVOLVE lr_*` counters
  (`lr_cells_committed_applied` counts committed cell swaps).
- `src/policy/SetupLegacyPolicy.hh`: `LrStats` and `lagrangianSizing` declaration.
