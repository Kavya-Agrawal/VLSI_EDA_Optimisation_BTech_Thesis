# Global TILOS-style sensitivity sizing with TNS-share endpoint weights

## Problem
Champion recovery (`runTnsRecovery`) upsizes one driver per worst path by local stage delay
and stalls at a local optimum; stages that cannot be upsized (FA/HA chains) are only helped
by strengthening their drivers, which single-cell trials do not credit.

## Current heuristic
`src/policy/SetupLegacyPolicy.cc: runTnsRecovery` (greedy single-driver trials + slack reclaim).

## New approach
After greedy + reclaim, up to 3 rounds of `sensitivitySizing`:
1. `collectSensitivityCandidates`: expand worst paths of up to 400 violating endpoints; each
   data-path driver gets weight = sum of -slack (its share of TNS). For every stronger
   equivalent master score = weight * [dR*Cout*(1+0.5) - R_prev*max(0,dCin)] / dArea:
   own-arc gain, downstream gain through the improved output slew (0.5 slew->delay), minus
   the upstream penalty of the larger input cap on the previous driver. Max-cap limits of the
   new cell and of the previous driver are respected. Best master per driver is kept.
2. Ranked cells are packed into batches of 8 mutually non-adjacent instances (no shared nets).
3. Each batch is applied as one journal; accepted only if WNS >= ratcheted floor and TNS
   improves (measured by real incremental STA), else rolled back and bisected (reuses
   `tryReclaimGroup`). Eval budget 120 per round (count-based, deterministic).

## Why WNS/TNS should improve
Global ranking credits drivers of immovable stages and penalises upsizes that load the
previous stage, escaping the local optimum; batch commits explore joint moves that single
trials reject.

## What to look for in the path report
Stronger drivers (X2/X4) feeding FA/HA chains and shorter high-fanout critical stages; the
`RSZ_EVOLVE sens_committed_applied` count.

## Risks
Batch interactions make measured gain fall short of prediction (handled by bisect/rollback);
area growth (overMaxArea checked per batch); runtime (bounded eval counts).

## Files changed
- `src/policy/SetupLegacyPolicy.cc`: sensitivity candidate scoring, batch phase, RSZ_EVOLVE counters.
- `src/policy/SetupLegacyPolicy.hh`: declarations; `group` field on `ReclaimCandidate`.
