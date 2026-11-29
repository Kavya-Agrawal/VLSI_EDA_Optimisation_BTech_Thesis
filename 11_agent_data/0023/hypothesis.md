# Iteration 23 — Measured critical-sink load shielding (buffer the tolerant side sinks) for non-upsizable drivers as a third ILS move after champion recovery

cluster: `buffering`

# Plan for iteration 23: shielding non-critical side loads behind a buffer (buffering cluster)

## Observation

- **The champion is iteration 20.** It is an Iterated Local Search (ILS) that alternates greedy TNS recovery with measured slack reclamation (downsizing side loads). It scores +0.0031 vs baseline. Most of its gain came from one mechanism: making the critical net see less load. On ibex, WNS improved by 9.4 ps and TNS by 15.5 ns; JPEG TNS improved by 0.9 ns.
- **Iteration 22 showed that tuning acceptance inside that ILS is exhausted.** Its delta-debugging acceptance changed nothing (score −0.00000).
- **JPEG's worst paths are bounded by cells that cannot be upsized.** All top-10 JPEG paths are `deep_logic high_fanout slow_slew`. Their worst drivers are HA_X1/FA_X1 `/S` outputs with slews of 27–49 ns·1e-6 units and fanout 9–34. Nangate45 has no larger FA or HA, so sizing cannot touch these stages. Their only levers are input slew and the load they drive. Downsizing side loads (iteration 20) helps a little: JPEG WNS did not change, −0.0853 before and after. Iteration 21's TILOS-style sizing cost JPEG 2.9 ps of WNS, most likely by upsizing receivers on HA/FA nets and so adding cap.
- **AES shows the same pattern.** XOR2_X2 and OAI33_X1 drivers have slews of 61–75 with fanout 7–22. The gcd worst paths share `AOI21_X4@_604_` with fanout 8.
- **Ibex's 943-fanout AND2_X1 is on the launch-clock path** (iterations 6 and 18), so it is not a valid target.

## Cluster choice and why

**I chose buffering.** The last three iterations were setup_strategy (20), sizing (21) and setup_strategy (22), so rotating away from setup_strategy is right. Buffering is also the only cluster with a direct lever on the dominant JPEG/AES WNS limiter, which is load on drivers that cannot be upsized.

The six earlier buffering failures do not argue against this plan:
- They ran inside the stock loop (iterations 6, 7, 11, 15). This phase runs after the champion.
- They had zero applications (iteration 17). This plan makes activation a gate.
- They targeted clock-path drivers (iteration 18). This plan excludes clock pins.

## Hypothesis

**Problem.** On a violating net, the critical sink competes with non-critical side sinks for drive current. When the driver cannot be upsized (FA_X1/HA_X1, or a cell already at the largest size in its family), its delay and output slew are set by the total load. The extra slew also spreads to every downstream stage.

**Current heuristic.**
- The stock split-load move halves the sink set using a first-order RC ranking. It runs inside the greedy loop, which fails because it perturbs the trajectory.
- The champion ILS can only downsize side loads. That move is limited by those sinks' own slack and by their input-pin cap at minimum size.
- No phase ever moves the side sinks behind a buffer.

**New approach.** Add **critical-sink load isolation (shielding)** as a third move type in the champion's ILS, after greedy recovery and slack reclamation. For each violating data-path net whose driver is on a near-critical path, considered in order of the driver's share of critical-set endpoints:
1. Split the sinks into a critical group and a tolerant group. Critical sinks are those within *m* of the net's worst sink slack, where *m* is a fraction of the design's |WNS|, not a fixed number of ps. Tolerant sinks have slack ≥ the required budget.
2. Generate up to three alternatives, each a buffer of a different strength driving the tolerant group. The buffer is placed at the tolerant group's centroid, clamped onto the driver-to-centroid line.
3. Evaluate each alternative on a restored journal checkpoint with real STA (incremental parasitics) and commit the best one.

A move is accepted only if:
- WNS stays at or above a ratcheting floor anchored to the champion's final WNS,
- every endpoint in the critical set (within 3 ps of WNS) keeps or improves its slack, and
- design TNS improves.

The phase applies only where the driver cannot gain from sizing (no faster equivalent master, or the sizing move was already tried and rejected). That way it complements the sizing moves instead of competing with them.

**Why WNS and TNS improve.**
- Removing *k* side loads from an FA/HA `/S` net reduces both the arc delay and the output slew of that stage. The faster slew then speeds up the next 1–3 stages as well.
- This is the first lever that acts on the stages that limit JPEG and AES WNS.
- Tolerant sinks absorb the buffer delay out of slack they already have, so TNS does not get worse.

**Risks.**
- The buffer's input-pin cap may outweigh the removed load on short nets. Measured acceptance handles this.
- Legalization may displace cells. Only placements that legalize are kept; I check after `detailed_placement`.
- Runtime on JPEG. Each round is capped at 40 nets and 3 alternatives, with 2 ILS rounds.
- The new buffers may create DRV violations. Alternatives that do are rejected.

## Implementation sketch

- **`src/policy/SetupLegacyPolicy.cc/.hh`**
  - Call the champion's `runGreedyTnsRecovery` and slack-reclamation pass unchanged first, and print their kept counts (rule from iteration 20).
  - Add `runLoadShieldingPass()` inside the ILS loop, using the same journal and floor infrastructure.
  - Select targets with `collectShieldTargets()`. It walks the critical-set paths from launch CK→Q onward, which excludes clock pins and prints `clock_stages_excluded`. It ranks drivers by how many critical-set endpoints they appear on, and requires sink count ≥ 3 and at least 2 tolerant sinks.
- **`src/move/SplitLoadCandidate.cc/.hh`**
  - Add an apply variant that takes an explicit tolerant-sink set, a buffer master and a location. It reuses the existing journaled insert/undo path.
- **`src/move/SplitLoadGenerator.cc/.hh`**
  - Add `shieldAlternatives(driver, critMargin)`, which builds the partition and the three buffer-strength options.
  - Gate it so it is called only from the recovery phase. The stock loop must stay byte-identical; print the stock move counts to show this.
- **Counters:** `RSZ_EVOLVE shield: targets=, alternatives_evaluated=, committed=, rejected_wns=, rejected_endpoint=, fanout_before/after per committed net, predicted vs measured dWNS/dTNS`.

## Trigger estimate

The stock repair makes 1388 resizes on AES and 149 on ibex. Shielding does not change any of those, because the stock trajectory stays identical. It does alter the post-stock recovery decisions, which number about 30–60 per design (iterations 17 and 20).
- **Expected commits:** 5–25 per design, mostly on HA/FA/XOR nets. That is roughly 15–40% of recovery-phase decisions.
- **Expected evaluations:** about 120 alternatives on AES and JPEG.

## Success criteria

- `committed ≥ 1` on every design, with commits on JPEG HA_X1/FA_X1 `/S` nets and AES XOR2/OAI33 nets.
- **JPEG:** WNS better than −0.0853 by at least 1 ps, and the worst-path driver slew on HA/FA stages falls by ≥ 10%.
- **AES:** WNS better than −0.0234.
- No design's WNS gets worse by more than 0.5% of its period.
- Score vs champion ≥ +0.0003.
- The stock-phase move counts are identical to the champion's.

## Fallback

| If the run shows… | Then… |
|---|---|
| Zero commits | Log it as infrastructure (rule from iteration 18) and fix activation. Do not count it as evidence against the idea. |
| Commits but no WNS gain | The bottleneck is input slew, not load. Next iteration, switch to timing_model: rank recovery moves by slew propagated through non-upsizable stages. |
| One design regresses | Gate the move by a measurable feature: driver not upsizable, and tolerant-sink slack ≥ 2× the buffer delay. |

```json
{"cluster": "buffering", "title": "Measured critical-sink load shielding (buffer the tolerant side sinks) for non-upsizable drivers as a third ILS move after champion recovery", "hypothesis": "JPEG and AES WNS are limited by FA_X1/HA_X1/XOR stages with fanout 7-34 that sizing cannot speed up, and the champion can only downsize their side loads. Add a post-champion ILS move that splits a violating net's sinks into a critical group and a tolerant group (relative slack margin), and drives the tolerant group from a new buffer chosen best-of-3 by strength, placed at the tolerant centroid. Each alternative is evaluated on a restored journal checkpoint with real STA and committed only if WNS stays at or above a ratcheting champion-anchored floor, every critical-set endpoint keeps its slack, and TNS improves. Lower load and output slew on the non-upsizable stage shortens the worst paths directly, and tolerant sinks absorb the buffer delay from slack they already have. The stock loop and the champion recovery stay byte-identical; only data-path drivers after launch CK->Q are targeted.", "files": ["src/policy/SetupLegacyPolicy.cc", "src/policy/SetupLegacyPolicy.hh", "src/move/SplitLoadGenerator.cc", "src/move/SplitLoadGenerator.hh", "src/move/SplitLoadCandidate.cc", "src/move/SplitLoadCandidate.hh"], "evidence_iterations": [20, 21, 15, 17, 18], "success_criteria": "shield committed>=1 on all designs; JPEG WNS better than -0.0853 by >=1 ps and AES better than -0.0234, no design WNS loss >0.5% period, score vs champion >= +0.0003", "risk": "buffer input cap or legalization displacement may cancel the load reduction on short nets; JPEG runtime from measured alternatives", "rule_updates": "Load-isolation moves must print per-committed-net driver master, fanout before/after and driver output slew before/after, and must target only drivers on data paths with no faster equivalent master or a rejected sizing attempt."}
```
