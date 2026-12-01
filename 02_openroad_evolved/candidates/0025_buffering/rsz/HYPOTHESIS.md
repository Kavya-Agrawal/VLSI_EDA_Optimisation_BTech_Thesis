# Slack-gap k-way critical-sink shielding in the split-load move

## Problem
WNS on JPEG/AES is limited by non-upsizable FA/HA/XOR stages and register-Q
stages with fanout 7-34, where the critical sink pays for every side load. The
stock split-load move fires only above fanout 8, always moves exactly the
upper half of the sinks (by slack rank) behind one minimum-drive buffer placed
on top of the driver, whatever the slack distribution. Near-critical sinks
get moved behind a slow buffer, and clearly tolerant sinks stay on the driver
when the cut falls in the wrong place.

## Current heuristic
`src/move/SplitLoadGenerator.cc: chooseSplitLoads()`: fixed 50% rank split,
`lowestDriveBufferCell()`, buffer at driver location, fanout > 8 only.

## New approach
`SplitLoadGenerator::generate()` now builds a slack-gap k-way shielding plan:
1. Sinks are ordered by measured downstream slack (relative to the driver).
   Top-level ports and register clock pins always stay on the driver.
2. Critical-group boundaries are taken at the 12 largest slack gaps. For each
   boundary, the tolerant part is split into m in {1,2,3} groups at its
   largest internal slack gaps.
3. For every group, a buffer strength is chosen from 4 alternatives (lowest
   drive and the 25/50/75% drive-strength quantiles). A cell is feasible if the
   group's slack headroom is at least 1.25x the buffer delay computed with
   `Resizer::bufferDelay` (liberty) at the group load. The feasible cell with
   the smallest input cap wins.
4. Plan gain = driver drive resistance x (removed sink cap - added buffer
   input cap). The best feasible plan is emitted as one candidate that
   inserts one buffer per group at the group centroid (each still resized to
   the target slew). The stock half split stays as a fallback candidate
   where stock would have acted (fanout > 8).
5. Fanout threshold lowered from >8 to >5. Register Q drivers are admitted as
   path drivers (they come in as path-driver targets). Clock pins are never
   shielded.

## Why WNS/TNS should improve
Cutting the critical sink's load speeds up the slow FA/XOR/Q output transition
that dominates the worst paths. Only sinks whose headroom can pay for their
buffer delay are shielded, so the shielded groups should not become the new
worst path. Using several groups lets near-critical sinks sit behind a lightly
loaded, fast buffer while far-from-critical sinks share a larger one. The
legacy pass-level WNS/TNS check still rolls back bad passes.

## What to look for in the path report
- `shield*` buffer instances right after FA/HA/XOR or register Q pins on the
  worst paths, with lower slew and fanout on the critical stage.
- `RSZ_EVOLVE kway_shield_*` lines: `kway_shield_buffers_applied` (buffers
  still in the final netlist), `kway_shield_k2plus_applied` and
  `kway_shield_regq_applied`.

## Risks
- The model ignores the wire to the group centroid, so a shielded group can
  become critical. Rollback in the legacy pass covers this, and the 1.25
  safety factor limits it.
- More split-load activity (fanout 6-8 now eligible) adds area and buffers.
- `resizeToTargetSlew` can change the chosen strength (kept for DRV safety).
- Counters are printed when the generator is destroyed, i.e. once per
  move-generator set (normally once per repair phase).

## Files changed
- `src/move/SplitLoadGenerator.cc`: slack-gap k-way plan search, buffer
  strength choice, register-Q admission, stock fallback, RSZ_EVOLVE counters.
- `src/move/SplitLoadGenerator.hh`: destructor (counter report), buffer
  alternatives cache, shared stats.
- `src/move/SplitLoadCandidate.cc`: applies 1..3 buffers (one per group at its
  own location and cell) and records the inserted instances.
- `src/move/SplitLoadCandidate.hh`: `ShieldGroup`, `KwayShieldStats`, and the
  multi-group constructor (stock constructor kept).
