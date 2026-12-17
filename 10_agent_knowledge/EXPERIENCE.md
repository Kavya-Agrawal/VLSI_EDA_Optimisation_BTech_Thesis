# Experiment experience index

This is a derived, agent-friendly index. The durable source records are `iterations/<NNNN>.json`; raw evidence
remains in `02_openroad_evolved`, `06_evolved_results`, and `11_agent_data`. Regenerating this file never deletes
an iteration record.

Recorded iterations: **35** · valid algorithm experiments: **33**

## Iteration 1: crashed · unassigned
- **Evidence status:** infrastructure/no-code record; do not infer heuristic quality
- **Hypothesis:** Error: [('/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/champion/rsz/test/save_defok', '/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/candidates/0001_buffering/rsz/test/save_defok', "[Errno 2] No such file or directory: '/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/champion/rsz/test/save_defok'"), ('/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/02_openroad_evolved/
- **Score:** vs champion +0.00000; vs baseline +0.00000
- **Files planned:** (not recorded)
- **Files changed:** (none)

## Iteration 2: rejected · setup_strategy
- **Evidence status:** infrastructure/no-code record; do not infer heuristic quality
- **Hypothesis:** You've hit your 5-hour limit · resets 7:50am (Asia/Calcutta)
- **Score:** vs champion +0.00000; vs baseline +0.00000
- **Files planned:** (not recorded)
- **Files changed:** (none)
- **Verdict reasons:** score +0.00000 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.1742->-0.1742 ns (d +0.0000); TNS -7.626->-7.626 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.1083->-0.1083 ns (d +0.0000); TNS -14.773->-14.773 ns (d +0.000)**
- **nangate45/ibex: score +0.00000; WNS -0.2994->-0.2994 ns (d +0.0000); TNS -416.273->-416.273 ns (d +0.000)**

## Iteration 3: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Delay-gain driven multi-candidate gate sizing to eliminate critical-path slew degradation
- **Score:** vs champion +0.00000; vs baseline +0.00000
- **Files planned:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh
- **Files changed:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/move/SizeUpCandidate.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +153/-165 lines
- **Verdict reasons:** gates failed: //src/rsz/test:TestInsertBuffer=FAILED; //src/rsz/test:TestNestedJournal=FAILED; //src/rsz/test:TestPreChecks=FAILED; //src/rsz/test:TestResizer=FAILED; //src/rsz/test:cpp_tests=FAILED
- **Dominant cause:** build_api_mismatch
- **Lesson:** Candidate 0003 produced no timing evidence because the upsizeCell-to-upsizeCells API change broke test compilation, and all ten smoke logs failed during helper initialization.
- **Dead end:** Repeating the incompatible API rename without migrating callers will fail gates before timing evaluation.
- **Recommended next cluster:** sizing
- **Bad changes:** SizeUpGenerator.hh replaced upsizeCell with upsizeCells while TestResizer.cc retained the old API, producing five compiler errors., Smoke success reporting accepted ten logs containing missing helpers.tcl errors.
- **Files to revisit:** src/rsz/src/move/SizeUpGenerator.hh, src/rsz/src/move/SizeUpGenerator.cc, src/rsz/test/cpp/TestResizer.cc

## Iteration 4: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Isolate absolute delay-gain ranking with API-compatible single-candidate sizing
- **Score:** vs champion +0.00000; vs baseline +0.00000
- **Files planned:** src/move/SizeUpGenerator.cc, test/cpp/TestResizer.cc
- **Files changed:** src/move/SizeUpGenerator.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +64/-73 lines
- **Verdict reasons:** gates failed: //src/rsz/test:TestResizer=FAILED; //src/rsz/test:cpp_tests=FAILED
- **Dominant cause:** unit_test_selection_contract_mismatch
- **Lesson:** Absolute stage-gain ranking changed rising-edge replacement selection and failed unit gates before any benchmark timing benefit could be measured.
- **Dead end:** Repeating the same gate-failing absolute-gain selector without resolving its selection contract cannot produce evaluable timing evidence.
- **Recommended next cluster:** sizing
- **Bad changes:** src/rsz/src/move/SizeUpGenerator.cc: replacing cost-normalized ranking with absolute gain conflicts with two existing rising-edge master assertions; timing impact is unmeasured.
- **Files to revisit:** src/rsz/src/move/SizeUpGenerator.cc, src/rsz/test/cpp/TestResizer.cc
- **Files to avoid:** src/rsz/src/move/SizeUpGenerator.hh, src/rsz/src/move/SizeUpCandidate.cc

## Iteration 5: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Recover suppressed sizing moves with cost-ranked feasible replacement selection
- **Score:** vs champion +0.00000; vs baseline +0.00000
- **Files planned:** src/move/SizeUpGenerator.cc, test/cpp/TestResizer.cc
- **Files changed:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +115/-17 lines
- **Verdict reasons:** score +0.00000 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.1742->-0.1742 ns (d +0.0000); TNS -7.626->-7.626 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.1083->-0.1083 ns (d +0.0000); TNS -14.773->-14.773 ns (d +0.000)**
- **nangate45/ibex: score +0.00000; WNS -0.2994->-0.2994 ns (d +0.0000); TNS -416.273->-416.273 ns (d +0.000)**
- **Dominant cause:** high_fanout
- **Lesson:** Moving upstream max-capacitance feasibility into sizing selection preserved compatibility but produced zero incremental tier-A timing benefit.
- **Dead end:** Do not repeat feasible-runner-up sizing selection without measured recovery opportunities and attributable endpoint gains.
- **Recommended next cluster:** buffering
- **Good changes:** src/move/SizeUpGenerator.cc and src/move/SizeUpGenerator.hh preserved the protected upsizeCell API; all supplied unit and smoke gates passed, but no timing benefit was measured.
- **Bad changes:** src/move/SizeUpGenerator.cc moved replacementPreservesMaxCap into contender selection with zero measured WNS, TNS, or reported endpoint improvement.
- **Files to revisit:** src/move/SplitLoadGenerator.cc, src/move/BufferGenerator.cc, src/move/CloneGenerator.cc, src/policy/SetupLegacyPolicy.cc
- **Files to avoid:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh

## Iteration 6: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Enable shared-critical-data rebuffering beyond the blanket fanout cutoff
- **Score:** vs champion -0.00039; vs baseline -0.00039
- **Files planned:** src/move/BufferGenerator.cc
- **Files changed:** src/move/BufferGenerator.cc, src/move/BufferGenerator.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +120/-7 lines
- **Verdict reasons:** score -0.00039 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.1742->-0.1742 ns (d +0.0000); TNS -7.626->-7.626 ns (d +0.000)**
- **nangate45/aes: score -0.00236; WNS -0.1083->-0.1112 ns (d -0.0029); TNS -14.773->-15.027 ns (d -0.253)**
- **nangate45/ibex: score +0.00119; WNS -0.2994->-0.2978 ns (d +0.0016); TNS -416.273->-401.637 ns (d +14.636)**
- **Dominant cause:** deep_logic
- **Lesson:** High-fanout eligibility reduced Ibex TNS by 3.52% but failed promotion because AES regressed and retained repairs on the intended drivers were not established.
- **Dead end:** Do not repeat fanout eligibility expansion without retained-driver attribution and post-legalization collateral checks.
- **Recommended next cluster:** buffering
- **Good changes:** src/rsz/src/move/BufferGenerator.cc preserves low-fanout eligibility, net protections, and clock exclusion; GCD timing remained identical., The eligibility-only candidate reduced Ibex TNS by 14.636 ns, but the specific retained rebuffer mechanism remains unverified.
- **Bad changes:** src/rsz/src/move/BufferGenerator.cc enables high-fanout candidates by default without demonstrating post-legalization benefit across affected branches; AES WNS and TNS regressed., Reusing BufferCandidate and Rebuffer unchanged did not establish retained repairs on fanout-22/31/45 targets or meet the 20 ps Ibex WNS target.
- **Files to revisit:** src/rsz/src/move/BufferGenerator.cc, src/rsz/src/move/BufferCandidate.cc, src/rsz/src/Rebuffer.cc, src/rsz/src/Optimizer.cc, src/rsz/src/RepairTargetCollector.cc
- **Files to avoid:** src/rsz/src/move/BufferGenerator.hh

## Iteration 7: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Choose split-load partitions by branch slack budgets instead of half the sink count
- **Score:** vs champion -0.00156; vs baseline -0.00156
- **Files planned:** src/move/SplitLoadGenerator.cc
- **Files changed:** src/move/SplitLoadGenerator.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +231/-36 lines
- **Verdict reasons:** score -0.00156 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.1742->-0.1742 ns (d +0.0000); TNS -7.626->-7.626 ns (d +0.000)**
- **nangate45/aes: score -0.00467; WNS -0.1083->-0.1136 ns (d -0.0053); TNS -14.773->-15.758 ns (d -0.985)**
- **nangate45/ibex: score +0.00000; WNS -0.2994->-0.2994 ns (d +0.0000); TNS -416.273->-416.273 ns (d +0.000)**
- **Dominant cause:** high_fanout
- **Lesson:** Capacitance-aware prefix selection with predicted moved-load safety regressed AES WNS by 5.341 ps and TNS by 0.984591 ns, so split retention requires measured affected-endpoint checks after legalization.
- **Dead end:** Do not repeat prediction-only prefix replacement without attributing retained splits and verifying post-legalization collateral.
- **Recommended next cluster:** buffering
- **Bad changes:** src/rsz/src/move/SplitLoadGenerator.cc: prefix selection replacement regressed AES and produced no measured GCD or Ibex benefit, src/rsz/src/move/SplitLoadGenerator.cc: HPWL capacitance and gate-delay prediction omits wire resistance and downstream slew propagation
- **Files to revisit:** src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/SplitLoadCandidate.cc, src/rsz/src/Optimizer.cc
- **Files to avoid:** src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/move/SizeUpCandidate.cc

## Iteration 8: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Select LEGACY path repairs by journaled measured WNS/TNS gain
- **Score:** vs champion +0.00063; vs baseline +0.00063
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +305/-20 lines
- **Verdict reasons:** nangate45/jpeg: candidate evaluation failed (timeout); score +0.00063 below required gain +0.00200; instrumentation missing: no RSZ_EVOLVE counter lines printed, cannot tell if the new logic ran
- **nangate45/gcd: score +0.00616; WNS -0.0234->-0.0201 ns (d +0.0032); TNS -0.475->-0.376 ns (d +0.099)**
- **nangate45/aes: score -0.01167; WNS -0.0258->-0.0426 ns (d -0.0168); TNS -1.141->-1.689 ns (d -0.548)**
- **nangate45/ibex: score +0.00739; WNS -0.0794->-0.0605 ns (d +0.0189); TNS -65.665->-8.111 ns (d +57.554)**
- **Dominant cause:** high_fanout
- **Lesson:** Shared-cone repair coincided with a 57.554 ns Ibex TNS gain, but uninstrumented local monotonic trials did not establish final-placement safety or runtime feasibility.
- **Dead end:** Do not repeat uncapped exhaustive journaled search with graph-wide electrical scans and one winner per pass without execution counters and final-placement validation.
- **Recommended next cluster:** setup_strategy
- **Good changes:** Global TNS-aware scoring and checkpoint promotion in src/policy/SetupLegacyPolicy.cc remain plausible mechanisms for shared-endpoint benefit; causal attribution is unverified., Winner regeneration and measured replay in src/policy/SetupLegacyPolicy.cc provide a verification point that needs explicit counters.
- **Bad changes:** Exhaustive regeneration, timing refresh, and graph-wide DRV scans in src/policy/SetupLegacyPolicy.cc create a plausible runtime bottleneck; JPEG timed out at 1800.95 seconds., Strict isolated-move admission and one winner per pass in src/policy/SetupLegacyPolicy.cc may suppress useful AES repair sequences., Local acceptance in src/policy/SetupLegacyPolicy.cc does not enforce gain survival after final detailed placement.
- **Files to revisit:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/MoveCommitter.cc, src/move/CloneGenerator.cc, src/move/BufferGenerator.cc, src/move/SizeUpGenerator.cc
- **Files to avoid:** src/move/SizeUpMtGenerator.cc, src/move/RebufferMtGenerator.cc

## Iteration 9: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Rank repair targets by slack-weighted count of violating endpoints sharing each driver (multi-endpoint path-sharing) instead of per-path load delay
- **Score:** vs champion -0.00276; vs baseline -0.00276
- **Files planned:** src/policy/SetupLegacyBase.cc, src/policy/SetupLegacyBase.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyBase.cc, src/policy/SetupLegacyBase.hh, src/Optimizer.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +168/-0 lines
- **Verdict reasons:** score -0.00276 below required gain +0.00200
- **nangate45/gcd: score -0.00232; WNS -0.0234->-0.0255 ns (d -0.0022); TNS -0.475->-0.443 ns (d +0.031)**
- **nangate45/aes: score -0.01025; WNS -0.0258->-0.0404 ns (d -0.0146); TNS -1.141->-1.816 ns (d -0.675)**
- **nangate45/ibex: score +0.00498; WNS -0.0794->-0.0659 ns (d +0.0135); TNS -65.665->-31.338 ns (d +34.327)**
- **nangate45/jpeg: score -0.00344; WNS -0.0866->-0.0931 ns (d -0.0064); TNS -32.403->-36.094 ns (d -3.691)**
- **Dominant cause:** deep_logic
- **Lesson:** Shared-criticality ranking reduced Ibex TNS magnitude by 52.28% but changed repair trajectories enough to worsen AES and JPEG, so sharing needs bounded influence and evidence of structural concentration.
- **Dead end:** Applying load_delay*(1+share) broadly while keeping acceptance and generators stock does not preserve the move mix or protect QoR.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyBase.cc: shared-criticality target ranking coincided with Ibex TNS improving by 34.327145 ns and increased resizing and cloning, src/rsz/src/policy/SetupLegacyBase.cc: changed-first counters establish that the new ranking executed and materially affected target selection
- **Bad changes:** src/rsz/src/policy/SetupLegacyBase.cc: uncapped-influence share multiplication changed JPEG's first target on 92.8% of ranking passes while resizes fell from 282 to 54, src/rsz/src/policy/SetupLegacyBase.cc: broad shared ranking failed the AES near-stock prediction, with TNS magnitude increasing 59.17%, src/rsz/src/policy/SetupLegacyBase.hh: the 400-path cap and 25-call refresh bound path expansion but do not ensure repairability, freshness, or measured build cost
- **Files to revisit:** src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/policy/SetupLegacyBase.hh
- **Files to avoid:** src/rsz/src/MoveCommitter.cc, src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/move/BufferGenerator.cc, src/rsz/src/move/CloneGenerator.cc

## Iteration 10: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Criticality-weighted (Lagrangian-style) cell selection that charges upstream and side-load delay by their violation weight
- **Score:** vs champion +0.00000; vs baseline +0.00000
- **Files planned:** src/move/SizeUpGenerator.cc, src/DelayEstimator.cc, src/DelayEstimator.hh, src/LRSubproblem.cc
- **Files changed:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +152/-14 lines
- **Verdict reasons:** score +0.00000 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.0234->-0.0234 ns (d +0.0000); TNS -0.475->-0.475 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0258->-0.0258 ns (d +0.0000); TNS -1.141->-1.134 ns (d +0.007)**
- **nangate45/ibex: score +0.00000; WNS -0.0794->-0.0794 ns (d +0.0000); TNS -65.665->-65.665 ns (d +0.000)**
- **nangate45/jpeg: score +0.00000; WNS -0.0866->-0.0866 ns (d +0.0000); TNS -32.403->-32.403 ns (d +0.000)**
- **Dominant cause:** high_fanout
- **Lesson:** Neighbour weighting activated on 5078 of 5086 size selections but changed only 23 choices, improving AES TNS by 0.007183 ns without WNS gain; prioritize shared-net topology repair.
- **Dead end:** Repeating capped input-capacitance penalty tuning within unchanged stock eligibility does not address the measured Ibex and JPEG bottlenecks.
- **Recommended next cluster:** buffering
- **Good changes:** src/rsz/src/move/SizeUpGenerator.cc: counters distinguish weighted-score activation from actual master-choice changes., src/rsz/src/move/SizeUpGenerator.cc: retaining stock eligibility and zero-neighbour scoring fallback preserved passing compatibility gates.
- **Bad changes:** src/rsz/src/move/SizeUpGenerator.cc: capped aggregate neighbour weighting changed no JPEG choices and yielded no Ibex timing improvement., src/rsz/src/move/SizeUpGenerator.cc: selecting a replacement despite a negative weighted score prevents explicit rejection of predicted collateral loss.
- **Files to revisit:** src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/BufferGenerator.cc, src/rsz/src/Rebuffer.cc, src/rsz/src/move/CloneGenerator.cc, src/rsz/src/move/SizeUpGenerator.cc
- **Files to avoid:** src/rsz/src/move/SizeUpMatchGenerator.cc, src/rsz/src/move/SizeUpMtGenerator.cc

## Iteration 11: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** TNS-aware van Ginneken: carry per-option total sink violation and choose the lowest-TNS tree among those within epsilon of the best worst-sink slack
- **Score:** vs champion -0.00004; vs baseline -0.00004
- **Files planned:** src/Rebuffer.cc, src/Rebuffer.hh, src/BufferedNet.cc, src/BufferedNet.hh
- **Files changed:** src/Rebuffer.cc, src/Rebuffer.hh, src/move/RebufferMtGenerator.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +182/-16 lines
- **Verdict reasons:** score -0.00004 below required gain +0.00200; instrumentation missing: no RSZ_EVOLVE counter lines printed, cannot tell if the new logic ran
- **nangate45/gcd: score +0.00000; WNS -0.0234->-0.0234 ns (d +0.0000); TNS -0.475->-0.475 ns (d +0.000)**
- **nangate45/aes: score -0.00015; WNS -0.0258->-0.0259 ns (d -0.0001); TNS -1.141->-1.292 ns (d -0.151)**
- **nangate45/ibex: score +0.00000; WNS -0.0794->-0.0794 ns (d +0.0000); TNS -65.665->-65.665 ns (d +0.000)**
- **nangate45/jpeg: score -0.00000; WNS -0.0866->-0.0866 ns (d -0.0000); TNS -32.403->-32.356 ns (d +0.047)**
- **Dominant cause:** deep_logic
- **Lesson:** Root-only sink-violation reranking left Ibex unchanged and traded a 0.047038 ns JPEG TNS gain for a 0.150839 ns AES loss; verify activation and actual endpoint TNS before testing V-aware Pareto retention.
- **Dead end:** Do not repeat global endpoint reordering or promote uninstrumented root-only V reranking as a substitute for three-dimensional Pareto retention.
- **Recommended next cluster:** buffering
- **Bad changes:** src/rsz/src/Rebuffer.cc: chooseLowestTnsOption reranking coincided with AES TNS regression and no Ibex timing benefit; causality is unverified., src/rsz/src/Rebuffer.cc: V is evaluated only on surviving root options, leaving two-dimensional pruning unchanged., src/rsz/src/move/RebufferMtGenerator.cc: added counter reporting produced no captured RSZ_EVOLVE lines.
- **Files to revisit:** src/rsz/src/Rebuffer.cc, src/rsz/src/Rebuffer.hh, src/rsz/src/BufferedNet.hh, src/rsz/src/BufferedNet.cc, src/rsz/src/move/RebufferMtGenerator.cc, src/rsz/src/move/RebufferMtCandidate.cc, src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/move/CloneGenerator.cc
- **Files to avoid:** src/rsz/src/RepairSetupAnalysisTarget.cc

## Iteration 12: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** TNS-weighted lexicographic acceptance (WNS guard band + design TNS gain) replacing endpoint-only slack acceptance in the LEGACY repair loop
- **Score:** vs champion -0.00493; vs baseline -0.00493
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/policy/SetupLegacyBase.cc, src/policy/SetupLegacyBase.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/policy/SetupLegacyBase.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +108/-9 lines
- **Verdict reasons:** score -0.00493 below required gain +0.00200
- **nangate45/gcd: score -0.00379; WNS -0.0234->-0.0260 ns (d -0.0026); TNS -0.475->-0.491 ns (d -0.016)**
- **nangate45/aes: score -0.01278; WNS -0.0258->-0.0445 ns (d -0.0187); TNS -1.141->-1.361 ns (d -0.220)**
- **nangate45/ibex: score -0.00061; WNS -0.0794->-0.0839 ns (d -0.0045); TNS -65.665->-54.039 ns (d +11.627)**
- **nangate45/jpeg: score -0.00254; WNS -0.0866->-0.0918 ns (d -0.0052); TNS -32.403->-31.506 ns (d +0.897)**
- **Dominant cause:** high_fanout
- **Lesson:** TNS-aware pass promotion improved Ibex TNS by 11.627 ns, but rolling checkpoint guards and stock-pass vetoes worsened WNS on every design and failed to protect AES.
- **Dead end:** Do not repeat the combined rolling 1 ps guard, violator-weighted acceptance, and 2x TNS-loss veto as a global threshold-tuning experiment.
- **Recommended next cluster:** setup_strategy
- **Good changes:** Design-TNS-aware checkpoint promotion in src/rsz/src/policy/SetupLegacyPolicy.cc coincided with Ibex's 11.627 ns TNS gain; isolate its four acceptance flips before retaining it.
- **Bad changes:** Rolling 1 ps WNS tolerance in src/rsz/src/policy/SetupLegacyPolicy.cc does not impose a cumulative WNS budget., Stock-pass TNS-loss veto in src/rsz/src/policy/SetupLegacyPolicy.cc fired 585 times on AES without preventing worse final WNS and TNS., Combined acceptance changes altered repair trajectories despite unchanged target ranking and move generators.
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/policy/SetupLegacyPolicy.hh, src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/policy/SetupLegacyBase.hh
- **Files to avoid:** src/rsz/src/RepairTargetCollector.cc, src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/policy/SetupParallelEvalPolicy.cc

## Iteration 13: accepted · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Two-phase repair: unchanged stock LEGACY loop, then a bottleneck-driven TNS-recovery phase with a hard post-stock WNS floor
- **Score:** vs champion +0.00206; vs baseline +0.00206
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/policy/BottleneckAnalysis.cc, src/policy/BottleneckAnalysis.hh, src/Optimizer.cc
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +201/-0 lines
- **nangate45/gcd: score +0.00399; WNS -0.0234->-0.0222 ns (d +0.0012); TNS -0.475->-0.342 ns (d +0.133)**
- **nangate45/aes: score +0.00124; WNS -0.0258->-0.0241 ns (d +0.0017); TNS -1.141->-0.999 ns (d +0.142)**
- **nangate45/ibex: score +0.00227; WNS -0.0794->-0.0742 ns (d +0.0052); TNS -65.665->-44.399 ns (d +21.266)**
- **nangate45/jpeg: score +0.00074; WNS -0.0866->-0.0853 ns (d +0.0013); TNS -32.403->-31.151 ns (d +1.253)**
- **Dominant cause:** high_fanout
- **Lesson:** A separate journaled TNS recovery phase with a fixed stock-WNS floor improved WNS on all four designs and reduced Ibex TNS by 32.39%, while still permitting individual endpoint regressions.
- **Dead end:** Do not reintroduce shared-cone/TNS ranking inside the stock greedy loop: iterations 8, 9 and 12 traded Ibex gains for AES/gcd/JPEG WNS losses.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc::runTnsRecovery preserves the stock trajectory and ranks shared drivers for a separate recovery phase, Fixed stock-WNS acceptance, measured incremental TNS acceptance and journal rollback filter harmful recovery trials
- **Bad changes:** Global WNS/TNS acceptance permits local losses, including Ibex instr_addr_o[22] becoming violating, Top-50 coverage, three attempts per driver and fixed within-round ranking may limit search; this is not established as the cause of endpoint regressions
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/policy/SetupLegacyPolicy.hh
- **Files to avoid:** src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/move/CloneGenerator.cc, src/rsz/src/Rebuffer.cc, src/rsz/src/SkewBudget.cc

## Iteration 14: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Joint path-window sizing by dynamic programming as a compound move inside the post-stock TNS-recovery phase
- **Score:** vs champion -0.00038; vs baseline +0.00168
- **Files planned:** src/move/PathWindowSizingGenerator.cc, src/move/PathWindowSizingGenerator.hh, src/LRSubproblem.cc, src/LRSubproblem.hh, src/policy/SetupLegacyPolicy.cc
- **Files changed:** src/policy/SetupLegacyPolicy.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +410/-17 lines
- **Verdict reasons:** score -0.00038 below required gain +0.00200
- **nangate45/gcd: score +0.00001; WNS -0.0222->-0.0222 ns (d -0.0000); TNS -0.342->-0.339 ns (d +0.003)**
- **nangate45/aes: score +0.00000; WNS -0.0241->-0.0241 ns (d +0.0000); TNS -0.999->-0.992 ns (d +0.007)**
- **nangate45/ibex: score -0.00089; WNS -0.0742->-0.0794 ns (d -0.0052); TNS -44.399->-34.985 ns (d +9.415)**
- **nangate45/jpeg: score -0.00064; WNS -0.0853->-0.0866 ns (d -0.0013); TNS -31.151->-31.095 ns (d +0.056)**
- **Dominant cause:** high_fanout
- **Lesson:** Joint sizing under a fixed stock-WNS floor displaced recovery moves and improved Ibex TNS by 21.20% versus champion while surrendering 5.205 ps of Ibex WNS and 1.289 ps of JPEG WNS.
- **Dead end:** Do not repeat default-slew four-stage master-only DP before fallback recovery under only a fixed stock-WNS floor; JPEG rejected 49 of 75 DP trials for WNS and retained the same 34 total recovery moves.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc compound journals and measured STA acceptance retained 15 Ibex and 14 JPEG DP trials, though their isolated TNS contribution is unmeasured, src/rsz/src/policy/SetupLegacyPolicy.cc window_dp counters expose predicted-gain failures and distinguish joint proposals from retained moves
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc::planWindow omits propagated input slew and explicit endpoint-violation weighting of side loads, src/rsz/src/policy/SetupLegacyPolicy.cc::runTnsRecovery tries DP first, skips fallback after acceptance and consumes the shared recovery budget, src/rsz/src/policy/SetupLegacyPolicy.cc fixed stock-WNS acceptance permits losing WNS gains already achieved during recovery
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/BufferGenerator.cc, src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/CloneGenerator.cc
- **Files to avoid:** src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/SkewBudget.cc

## Iteration 15: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** TNS-weighted critical-sink isolation with measured cut-point search on shared bottleneck nets, inside the post-stock recovery phase
- **Score:** vs champion -0.00064; vs baseline +0.00142
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/CloneGenerator.cc, src/move/CloneGenerator.hh
- **Files changed:** src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +186/-28 lines
- **Verdict reasons:** score -0.00064 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.0222->-0.0222 ns (d +0.0000); TNS -0.342->-0.342 ns (d +0.000)**
- **nangate45/aes: score -0.00128; WNS -0.0241->-0.0260 ns (d -0.0018); TNS -0.999->-1.057 ns (d -0.059)**
- **nangate45/ibex: score +0.00007; WNS -0.0742->-0.0740 ns (d +0.0002); TNS -44.399->-44.244 ns (d +0.155)**
- **nangate45/jpeg: score -0.00134; WNS -0.0853->-0.0880 ns (d -0.0027); TNS -31.151->-30.918 ns (d +0.233)**
- **Dominant cause:** deep_logic
- **Lesson:** Immediate-sink model-ranked SplitLoad cuts inside the stock loop regressed champion-relative score; test downstream-weighted cuts in an isolated measured phase with a monotonic WNS floor.
- **Dead end:** Do not repeat greedy-loop cut reranking with a first-order RC model and one lowest-drive buffer at the driver location.
- **Recommended next cluster:** buffering
- **Bad changes:** src/rsz/src/move/SplitLoadGenerator.cc: rankCutPoints changes stock-loop candidate ordering and yields score -0.00064 versus champion., src/rsz/src/move/SplitLoadGenerator.cc: immediate sink slack does not implement downstream violating-endpoint weighting., src/rsz/src/move/SplitLoadGenerator.cc: lowestDriveBufferCell and driver-location placement omit buffer-size and centroid searches.
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/SplitLoadCandidate.cc
- **Files to avoid:** src/rsz/src/policy/SetupParallelEvalPolicy.cc, src/rsz/src/SkewBudget.hh

## Iteration 16: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Lagrangian endpoint pricing with best-of-k measured moves and a ratcheting WNS floor in the post-stock TNS-recovery phase
- **Score:** vs champion -0.00014; vs baseline +0.00192
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +338/-17 lines
- **Verdict reasons:** score -0.00014 below required gain +0.00200
- **nangate45/gcd: score +0.00014; WNS -0.0222->-0.0222 ns (d -0.0000); TNS -0.342->-0.335 ns (d +0.007)**
- **nangate45/aes: score -0.00005; WNS -0.0241->-0.0242 ns (d -0.0001); TNS -0.999->-1.019 ns (d -0.020)**
- **nangate45/ibex: score -0.00067; WNS -0.0742->-0.0746 ns (d -0.0004); TNS -44.399->-57.068 ns (d -12.668)**
- **nangate45/jpeg: score +0.00003; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-30.637 ns (d +0.513)**
- **Dominant cause:** high_fanout
- **Lesson:** Multiplicative endpoint prices retained Ibex's shared-driver bias and worsened TNS magnitude by 28.53% versus champion; isolate cone diversity and structural move coverage before retuning prices.
- **Dead end:** Do not repeat the bundled lambda-sum recovery replacement with only higher price growth or larger search budgets.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: measured alternatives selected later moves on 17 of 57 JPEG commits; JPEG TNS improved 0.513403 ns versus champion, although causal contribution is not isolated., src/rsz/src/policy/SetupLegacyPolicy.cc: six-round/600-trial bounds completed all four measured runs.
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: lambda-sum ranking over 400 paths and 50 drivers changed Ibex ordering in only one of six rounds., src/rsz/src/policy/SetupLegacyPolicy.cc: fixed 16-endpoint veto excludes most endpoints and initially nonviolating outputs., src/rsz/src/policy/SetupLegacyPolicy.cc: best-of-three move types does not ensure clone/split/buffer coverage.
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/CloneGenerator.cc, src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/BufferGenerator.cc, src/rsz/src/move/SizeUpGenerator.cc
- **Files to avoid:** src/sta/, src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/Optimizer.cc

## Iteration 17: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Required-time-ordered (LT-tree) fanout tree synthesis for shared high-fanout drivers as a measured move in the post-stock recovery phase
- **Score:** vs champion +0.00000; vs baseline +0.00206
- **Files planned:** src/Rebuffer.cc, src/Rebuffer.hh, src/move/BufferGenerator.cc, src/move/BufferGenerator.hh, src/policy/SetupLegacyPolicy.cc
- **Files changed:** src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/SplitLoadCandidate.cc, src/move/SplitLoadCandidate.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +404/-19 lines
- **Verdict reasons:** score +0.00000 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.0222->-0.0222 ns (d +0.0000); TNS -0.342->-0.342 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0241->-0.0241 ns (d +0.0000); TNS -0.999->-0.999 ns (d +0.000)**
- **nangate45/ibex: score +0.00000; WNS -0.0742->-0.0742 ns (d +0.0000); TNS -44.399->-44.399 ns (d +0.000)**
- **nangate45/jpeg: score +0.00000; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-31.151 ns (d +0.000)**
- **Dominant cause:** high_fanout
- **Lesson:** Zero applied trees and unchanged fanout 943 mean candidate 0017 did not test timing-driven load isolation; establish activation and measure feasible journaled variants before tuning the heuristic.
- **Dead end:** The current maximum-four-group lumped-RC prefilter produced zero applied trees and zero gain versus champion.
- **Recommended next cluster:** buffering
- **Good changes:** Inherited src/rsz/src/policy/SetupLegacyPolicy.cc::runTnsRecovery retained 17/22/30/34 moves across GCD/AES/Ibex/JPEG; no new 0017 mechanism demonstrated benefit.
- **Bad changes:** src/rsz/src/move/SplitLoadGenerator.cc screens 16 modeled variants but returns at most one and produced zero applied trees., src/rsz/src/move/SplitLoadCandidate.cc::applyFanoutTree does not resize the original driver., The shared generator lacks recovery-only gating, and recovery lacks the promised ratcheting WNS floor and near-zero endpoint guard.
- **Files to revisit:** src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/SplitLoadCandidate.cc, src/rsz/src/move/SplitLoadCandidate.hh, src/rsz/src/policy/SetupLegacyPolicy.cc
- **Files to avoid:** src/rsz/src/RepairHold.cc

## Iteration 18: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Measured best-of-k criticality-partitioned gate cloning (critical-sink replica + stock van Ginneken on tolerant sinks) for shared high-fanout drivers in the post-stock recovery phase
- **Score:** vs champion -0.00024; vs baseline +0.00182
- **Files planned:** src/move/CloneGenerator.cc, src/move/CloneGenerator.hh, src/move/CloneCandidate.cc, src/move/CloneCandidate.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/move/CloneGenerator.cc, src/move/CloneGenerator.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +108/-24 lines
- **Verdict reasons:** score -0.00024 below required gain +0.00200
- **nangate45/gcd: score +0.00000; WNS -0.0222->-0.0222 ns (d +0.0000); TNS -0.342->-0.342 ns (d +0.000)**
- **nangate45/aes: score -0.00013; WNS -0.0241->-0.0242 ns (d -0.0001); TNS -0.999->-1.179 ns (d -0.181)**
- **nangate45/ibex: score -0.00080; WNS -0.0742->-0.0773 ns (d -0.0030); TNS -44.399->-45.290 ns (d -0.891)**
- **nangate45/jpeg: score -0.00001; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-31.242 ns (d -0.091)**
- **Dominant cause:** deep_logic
- **Lesson:** Iteration 18 lost to champion because visit-dependent single-replica cloning did not implement the proposed atomic search, while Ibex's 943-load attributed driver belongs to the launch clock path rather than the data chain.
- **Dead end:** Do not repeat same-strength critical-fraction clone rotation without isolated atomic evaluation and verified data-path targeting.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: journaled STA evaluates measured WNS and TNS, but its benefit is inherited and does not establish a gain from iteration 18, src/rsz/src/move/CloneGenerator.cc: counters establish variant generation, though they do not measure committed moves
- **Bad changes:** src/rsz/src/move/CloneGenerator.cc: shared visit-dependent state changes clone proposals outside an explicit recovery-only search, src/rsz/src/move/CloneGenerator.cc: same-strength single-replica fractions omit upsizing, multiway splitting and tolerant-net rebuffering, src/rsz/src/policy/SetupLegacyPolicy.cc: fixed WNS floor and aggregate-TNS acceptance omit the proposed endpoint guard and best-variant comparison
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/CloneGenerator.cc, src/rsz/src/move/CloneGenerator.hh, src/rsz/src/move/CloneCandidate.cc, src/rsz/src/Rebuffer.cc
- **Files to avoid:** src/rsz/src/SkewBudget.cc, src/rsz/src/RepairDesign.cc

## Iteration 19: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Measured depth-2 beam search over coupled sizing sequences on data-path-only bottleneck stages, with ratcheting WNS floor and per-endpoint guard, in the post-stock recovery phase
- **Score:** vs champion -0.00145; vs baseline +0.00061
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +332/-16 lines
- **Verdict reasons:** score -0.00145 below required gain +0.00200
- **nangate45/gcd: score -0.00159; WNS -0.0222->-0.0229 ns (d -0.0007); TNS -0.342->-0.378 ns (d -0.036)**
- **nangate45/aes: score -0.00124; WNS -0.0241->-0.0258 ns (d -0.0017); TNS -0.999->-1.141 ns (d -0.142)**
- **nangate45/ibex: score -0.00227; WNS -0.0742->-0.0794 ns (d -0.0052); TNS -44.399->-65.665 ns (d -21.266)**
- **nangate45/jpeg: score -0.00070; WNS -0.0853->-0.0866 ns (d -0.0013); TNS -31.151->-31.878 ns (d -0.728)**
- **Dominant cause:** deep_logic
- **Lesson:** Measured depth-2 recovery improved JPEG baseline TNS by 0.525 ns but lost champion recovery because AES generated no trials and Ibex failed replay.
- **Dead end:** Do not replace champion greedy recovery with a fixed top-eight beam that regenerates moves during replay and cannot resize its dominant FA_X1/HA_X1 seeds.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: measured pair evaluation committed one JPEG pair with unchanged baseline WNS, src/rsz/src/policy/SetupLegacyPolicy.cc: measured single-move recovery improved GCD baseline TNS by 0.097 ns
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: runTnsRecovery bypasses champion runGreedyTnsRecovery, src/rsz/src/policy/SetupLegacyPolicy.cc: Cand stores pin names and exclusions rather than exact replayable operations, src/rsz/src/policy/SetupLegacyPolicy.cc: fixed top-eight seed selection produced zero AES trials, src/rsz/src/policy/SetupLegacyPolicy.cc: endpoint protection omits endpoints initially above +50 ps
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/policy/SetupLegacyPolicy.hh, src/rsz/src/policy/SetupLegacyBase.cc, src/rsz/src/MoveCommitter.cc, src/rsz/src/move/SizeUpGenerator.cc

## Iteration 20: accepted · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Iterated Local Search: champion greedy recovery alternated with measured batch slack-reclamation (downsizing positive-slack side loads of violating nets) under a champion-anchored ratcheting WNS floor
- **Score:** vs champion +0.00105; vs baseline +0.00311
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +375/-23 lines
- **nangate45/gcd: score +0.00059; WNS -0.0222->-0.0218 ns (d +0.0004); TNS -0.342->-0.338 ns (d +0.004)**
- **nangate45/aes: score +0.00049; WNS -0.0241->-0.0234 ns (d +0.0007); TNS -0.999->-0.963 ns (d +0.035)**
- **nangate45/ibex: score +0.00307; WNS -0.0742->-0.0649 ns (d +0.0094); TNS -44.399->-28.942 ns (d +15.457)**
- **nangate45/jpeg: score +0.00005; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -31.151->-30.235 ns (d +0.916)**

## Iteration 21: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Global TILOS-style sensitivity sizing with Lagrangian endpoint weights, slew-propagation and upstream-cap terms, as a measured batch phase after champion recovery
- **Score:** vs champion +0.00037; vs baseline +0.00348
- **Files planned:** src/LRSubproblem.cc, src/LRSubproblem.hh, src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +287/-25 lines
- **Verdict reasons:** nangate45/jpeg: regresses -0.00142 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
- **nangate45/gcd: score +0.00089; WNS -0.0218->-0.0214 ns (d +0.0004); TNS -0.338->-0.320 ns (d +0.018)**
- **nangate45/aes: score +0.00011; WNS -0.0234->-0.0234 ns (d -0.0000); TNS -0.963->-0.760 ns (d +0.204)**
- **nangate45/ibex: score +0.00190; WNS -0.0649->-0.0594 ns (d +0.0055); TNS -28.942->-17.514 ns (d +11.428)**
- **nangate45/jpeg: score -0.00142; WNS -0.0853->-0.0882 ns (d -0.0029); TNS -30.235->-29.297 ns (d +0.938)**

## Iteration 22: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Adaptive group-testing (delta-debugging) acceptance with critical-set Pareto guard for post-recovery sensitivity batches
- **Score:** vs champion -0.00000; vs baseline +0.00311
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc
- **Patch scope:** 1 files, +100/-32 lines
- **Verdict reasons:** score -0.00000 below required gain +0.00030
- **nangate45/gcd: score +0.00000; WNS -0.0218->-0.0218 ns (d +0.0000); TNS -0.338->-0.338 ns (d +0.000)**
- **nangate45/aes: score -0.00001; WNS -0.0234->-0.0234 ns (d +0.0000); TNS -0.963->-0.976 ns (d -0.012)**
- **nangate45/ibex: score +0.00000; WNS -0.0649->-0.0649 ns (d +0.0000); TNS -28.942->-28.942 ns (d +0.000)**
- **nangate45/jpeg: score +0.00000; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -30.235->-30.235 ns (d +0.000)**

## Iteration 23: accepted · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Measured critical-sink load shielding (buffer the tolerant side sinks) for non-upsizable drivers as a third ILS move after champion recovery
- **Score:** vs champion +0.00088; vs baseline +0.00399
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/SplitLoadCandidate.cc, src/move/SplitLoadCandidate.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +337/-24 lines
- **nangate45/gcd: score +0.00000; WNS -0.0218->-0.0218 ns (d +0.0000); TNS -0.338->-0.338 ns (d +0.000)**
- **nangate45/aes: score +0.00088; WNS -0.0234->-0.0222 ns (d +0.0013); TNS -0.963->-0.942 ns (d +0.021)**
- **nangate45/ibex: score +0.00265; WNS -0.0649->-0.0552 ns (d +0.0097); TNS -28.942->-24.601 ns (d +4.342)**
- **nangate45/jpeg: score +0.00000; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -30.235->-30.156 ns (d +0.079)**
- **Dominant cause:** slow_slew
- **Lesson:** Centroid load shielding with real STA succeeds and commits on AES and Ibex, but ultra-high fanout nets with identical sink slacks require balanced tree decomposition, and unmonitored positive endpoints must be guarded against post-shield recovery regressions.
- **Dead end:** Single-buffer centroid insertion with a fixed relative-slack margin fails to activate on ultra-high fanout control nets whose sinks share identical arrival times.
- **Recommended next cluster:** buffering
- **Good changes:** src/rsz/src/policy/SetupLegacyPolicy.cc::shieldTolerantLoads: Real STA checkpointing and best-of-3 buffer strength selection committed 9 buffers across AES, Ibex, and JPEG., src/rsz/src/policy/SetupLegacyPolicy.cc: Re-triggering greedy bottleneck recovery after successful shielding unlocked 79 additional sizing moves on Ibex.
- **Bad changes:** src/rsz/src/policy/SetupLegacyPolicy.cc: Restricting the 64-endpoint guard set strictly to initial violating endpoints allowed positive-slack output instr_addr_o[24] to regress by 43.5 ps into negative slack., src/rsz/src/policy/SetupLegacyPolicy.cc: Skipping sequential drivers left the shared launch register ddin[8]/Q unbuffered across all 5 worst JPEG paths.
- **Files to revisit:** src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/policy/SetupLegacyPolicy.hh
- **Files to avoid:** src/rsz/src/RepairHold.cc

## Iteration 24: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Lagrangian (TILOS) sensitivity batch sizing as a fourth ILS move after champion shielding, with per-endpoint critical-set and positive-endpoint guards
- **Score:** vs champion -0.00102; vs baseline +0.00258
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +353/-28 lines
- **Verdict reasons:** nangate45/ibex: candidate evaluation failed (timeout); nangate45/jpeg: candidate evaluation failed (timeout); nangate45/gcd: regresses -0.00209 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise; score -0.00102 below required gain +0.00030
- **nangate45/gcd: score -0.00209; WNS -0.0218->-0.0232 ns (d -0.0014); TNS -0.338->-0.351 ns (d -0.013)**
- **nangate45/aes: score +0.00006; WNS -0.0222->-0.0222 ns (d +0.0000); TNS -0.942->-0.840 ns (d +0.102)**

## Iteration 25: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Slack-gap k-way critical-sink shielding (1-3 measured buffer groups) extended to register Q drivers, as the ILS shielding move
- **Score:** vs champion -0.00243; vs baseline +0.00223
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/SplitLoadCandidate.cc, src/move/SplitLoadCandidate.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +558/-87 lines
- **Verdict reasons:** nangate45/aes: WNS worse than reference by 1.21% of the period (limit 0.50%); nangate45/aes: regresses -0.00862 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise; score -0.00243 below required gain +0.00030
- **nangate45/gcd: score +0.00000; WNS -0.0218->-0.0218 ns (d +0.0000); TNS -0.338->-0.338 ns (d +0.000)**
- **nangate45/aes: score -0.00862; WNS -0.0222->-0.0311 ns (d -0.0089); TNS -0.942->-1.401 ns (d -0.459)**
- **nangate45/ibex: score -0.00111; WNS -0.0552->-0.0577 ns (d -0.0025); TNS -24.601->-32.959 ns (d -8.358)**
- **nangate45/jpeg: score +0.00001; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -30.156->-29.952 ns (d +0.204)**

## Iteration 26: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Multi-output, multi-endpoint commutative pin assignment by measured chain coordinate descent as a post-shielding ILS move
- **Score:** vs champion -0.00219; vs baseline +0.00247
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/SwapPinsEquivalence.cc, src/SwapPinsEquivalence.hh, src/move/SwapPinsCandidate.cc
- **Files changed:** src/move/SwapPinsGenerator.cc, src/move/SwapPinsGenerator.hh, src/move/SwapPinsCandidate.cc, src/move/SwapPinsCandidate.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +648/-48 lines
- **Verdict reasons:** nangate45/aes: WNS worse than reference by 0.59% of the period (limit 0.50%); nangate45/ibex: WNS worse than reference by 0.55% of the period (limit 0.50%); nangate45/aes: regresses -0.00415 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise; score -0.00219 below required gain +0.00030
- **nangate45/gcd: score -0.00037; WNS -0.0218->-0.0219 ns (d -0.0000); TNS -0.338->-0.368 ns (d -0.030)**
- **nangate45/aes: score -0.00415; WNS -0.0222->-0.0265 ns (d -0.0044); TNS -0.942->-0.919 ns (d +0.023)**
- **nangate45/ibex: score -0.00377; WNS -0.0552->-0.0660 ns (d -0.0109); TNS -24.601->-21.946 ns (d +2.654)**
- **nangate45/jpeg: score -0.00048; WNS -0.0853->-0.0860 ns (d -0.0007); TNS -30.156->-30.419 ns (d -0.264)**

## Iteration 27: rejected · buffering
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Balanced geometric fanout-tree decomposition for equi-critical high-fanout drivers as a round-guarded ILS move after champion shielding
- **Score:** vs champion -0.00227; vs baseline +0.00239
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/move/SplitLoadGenerator.cc, src/move/SplitLoadGenerator.hh, src/move/SplitLoadCandidate.cc, src/move/SplitLoadCandidate.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +396/-33 lines
- **Verdict reasons:** nangate45/aes: WNS worse than reference by 1.28% of the period (limit 0.50%); nangate45/aes: regresses -0.00906 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise; score -0.00227 below required gain +0.00030
- **nangate45/gcd: score +0.00000; WNS -0.0218->-0.0218 ns (d +0.0000); TNS -0.338->-0.338 ns (d +0.000)**
- **nangate45/aes: score -0.00906; WNS -0.0222->-0.0316 ns (d -0.0094); TNS -0.942->-1.356 ns (d -0.413)**
- **nangate45/ibex: score +0.00000; WNS -0.0552->-0.0552 ns (d +0.0000); TNS -24.601->-24.601 ns (d +0.000)**
- **nangate45/jpeg: score +0.00000; WNS -0.0853->-0.0853 ns (d +0.0000); TNS -30.156->-30.156 ns (d +0.000)**

## Iteration 28: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Perturbation-kick Iterated Local Search: replay archived near-miss moves as multi-move kicks on the worst-path cone, re-run champion recovery, accept only lexicographically better (WNS,TNS) states wit
- **Score:** vs champion -0.00174; vs baseline +0.00192
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/policy/SetupLegacyPolicy.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +297/-30 lines
- **Verdict reasons:** nangate45/aes: WNS worse than reference by 0.51% of the period (limit 0.50%); nangate45/ibex: DRV violations 0 -> 1; nangate45/jpeg: WNS worse than reference by 0.93% of the period (limit 0.50%); nangate45/jpeg: regresses -0.00658 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise; score -0.00174 below required gain +0.00030
- **nangate45/gcd: score +0.00000; WNS -0.0202->-0.0202 ns (d +0.0000); TNS -0.301->-0.301 ns (d +0.000)**
- **nangate45/aes: score -0.00368; WNS -0.0175->-0.0213 ns (d -0.0038); TNS -0.424->-0.649 ns (d -0.225)**
- **nangate45/ibex: score +0.00327; WNS -0.0361->-0.0269 ns (d +0.0093); TNS -3.392->-3.397 ns (d -0.005)**
- **nangate45/jpeg: score -0.00658; WNS -0.0874->-0.0967 ns (d -0.0093); TNS -27.915->-29.597 ns (d -1.682)**

## Iteration 29: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Multi-start pipeline portfolio: restart rounds (kick + champion recovery + bounded PARALLEL_EVAL) accepted only on final post-PE full-STA (WNS, DRV, TNS)
- **Score:** vs champion +0.00000; vs baseline +0.00367
- **Files planned:** src/Optimizer.cc, src/Optimizer.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/policy/SetupParallelEvalPolicy.cc, src/policy/SetupParallelEvalPolicy.hh
- **Files changed:** src/Optimizer.cc, src/Optimizer.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +391/-39 lines
- **Verdict reasons:** score +0.00000 below required gain +0.00030
- **nangate45/gcd: score +0.00000; WNS -0.0202->-0.0202 ns (d +0.0000); TNS -0.301->-0.301 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0175->-0.0175 ns (d +0.0000); TNS -0.424->-0.424 ns (d +0.000)**
- **nangate45/ibex: score +0.00000; WNS -0.0361->-0.0361 ns (d +0.0000); TNS -3.392->-3.392 ns (d +0.000)**
- **nangate45/jpeg: score +0.00000; WNS -0.0874->-0.0874 ns (d +0.0000); TNS -27.915->-27.915 ns (d +0.000)**

## Iteration 30: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Functional output re-implementation: replace critical outputs of single-size compound cells (HA_X1/FA_X1) with measured, resizable discrete gates as a final polish pass
- **Score:** vs champion +0.00153; vs baseline +0.00520
- **Files planned:** src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh
- **Files changed:** src/move/SizeUpGenerator.hh, src/move/SizeUpGenerator.cc, src/move/SizeUpCandidate.hh, src/move/SizeUpCandidate.cc, HYPOTHESIS.md
- **Patch scope:** 1 files, +648/-28 lines
- **Verdict reasons:** nangate45/ibex: DRV violations 0 -> 2
- **nangate45/gcd: score +0.00000; WNS -0.0202->-0.0202 ns (d +0.0000); TNS -0.301->-0.301 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0175->-0.0175 ns (d +0.0000); TNS -0.424->-0.424 ns (d +0.000)**
- **nangate45/ibex: score +0.00482; WNS -0.0361->-0.0226 ns (d +0.0135); TNS -3.392->-2.144 ns (d +1.248)**
- **nangate45/jpeg: score +0.00130; WNS -0.0874->-0.0855 ns (d +0.0019); TNS -27.915->-27.870 ns (d +0.045)**

## Iteration 31: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Critical-cone local resynthesis: k-cut Boolean matching of non-upsizable stages into resizable covers, DRV-first lexicographic acceptance, final polish pass after PARALLEL_EVAL
- **Score:** vs champion +0.00143; vs baseline +0.00510
- **Files planned:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/move/SizeUpCandidate.cc, src/move/SizeUpCandidate.hh, src/Optimizer.cc, src/Optimizer.hh
- **Files changed:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/move/SizeUpCandidate.cc, src/move/SizeUpCandidate.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +1028/-30 lines
- **Verdict reasons:** nangate45/ibex: WNS worse than reference by 0.98% of the period (limit 0.50%); nangate45/ibex: regresses -0.00691 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
- **nangate45/gcd: score -0.00130; WNS -0.0202->-0.0209 ns (d -0.0007); TNS -0.301->-0.306 ns (d -0.005)**
- **nangate45/aes: score +0.01197; WNS -0.0175->-0.0050 ns (d +0.0125); TNS -0.424->-0.106 ns (d +0.318)**
- **nangate45/ibex: score -0.00691; WNS -0.0361->-0.0556 ns (d -0.0195); TNS -3.392->-4.472 ns (d -1.080)**
- **nangate45/jpeg: score +0.00196; WNS -0.0874->-0.0845 ns (d +0.0029); TNS -27.915->-28.920 ns (d -1.005)**

## Iteration 32: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Measured operator racing: race re-implementation, k-cut resynthesis and their compositions from one post-PARALLEL_EVAL checkpoint and keep the lexicographically best (DRV, WNS, TNS) final state
- **Score:** vs champion +0.00169; vs baseline +0.00665
- **Files planned:** src/Optimizer.cc, src/Optimizer.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/move/SizeUpCandidate.cc, src/move/SizeUpCandidate.hh
- **Files changed:** src/Optimizer.cc, src/move/MoveGenerator.cc, src/move/MoveGenerator.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +1417/-31 lines
- **Verdict reasons:** nangate45/jpeg: candidate evaluation failed (timeout)
- **nangate45/gcd: score +0.00000; WNS -0.0202->-0.0202 ns (d +0.0000); TNS -0.301->-0.301 ns (d +0.000)**
- **nangate45/aes: score +0.00001; WNS -0.0175->-0.0175 ns (d +0.0000); TNS -0.424->-0.396 ns (d +0.028)**
- **nangate45/ibex: score +0.00506; WNS -0.0361->-0.0220 ns (d +0.0142); TNS -3.392->-1.668 ns (d +1.725)**
- **Dominant cause:** deep_logic
- **Lesson:** Guarded Boolean racing retained ibex's timing gain with zero DRVs, but did not retain AES's gain and failed overall because JPEG timed out.
- **Dead end:** Four-arm racing with per-cover full STA and activity-scaled budgets is not runtime-safe without a shared deadline.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/Optimizer.cc: checkpointed selection committed B then A on ibex for +14.171 ps WNS and +1.724525 ns TNS with DRV=0, src/Optimizer.cc: optional recovery rollback preserved guarded covers when recovery failed acceptance, src/policy/SetupLegacyPolicy.cc: per-cover rollback retained safe subsets instead of coupling every edit to whole-arm acceptance
- **Bad changes:** src/Optimizer.cc: four arms plus replay and repeated recovery lacked a total runtime bound; JPEG timed out, src/policy/SetupLegacyPolicy.cc: 864 GCD trials retained zero covers, src/move/MoveGenerator.cc: broad cover exploration produced only 53 provisional keeps from 3069 AES trials and no final WNS gain
- **Files to revisit:** src/Optimizer.cc, src/policy/SetupLegacyPolicy.cc, src/move/MoveGenerator.cc, src/RepairSetupAnalysisReport.cc
- **Files to avoid:** src/move/SizeUpGenerator.cc, src/move/SizeUpCandidate.cc

## Iteration 33: accepted · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Deadline-bounded UCB bandit portfolio over structural operators with compound (cover + compensating resize) journal acceptance as a post-PARALLEL_EVAL polish pass
- **Score:** vs champion +0.00166; vs baseline +0.00532
- **Files planned:** src/Optimizer.cc, src/Optimizer.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, src/move/MoveGenerator.cc, src/move/MoveGenerator.hh
- **Files changed:** src/Optimizer.cc, src/MoveCommitter.cc, src/MoveCommitter.hh, src/move/MoveGenerator.cc, src/move/MoveGenerator.hh, src/policy/SetupLegacyPolicy.cc, src/policy/SetupLegacyPolicy.hh, HYPOTHESIS.md
- **Patch scope:** 1 files, +1689/-35 lines
- **nangate45/gcd: score +0.00000; WNS -0.0202->-0.0202 ns (d +0.0000); TNS -0.301->-0.300 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0175->-0.0175 ns (d +0.0000); TNS -0.424->-0.424 ns (d +0.000)**
- **nangate45/ibex: score +0.00662; WNS -0.0361->-0.0176 ns (d +0.0186); TNS -3.392->-1.463 ns (d +1.929)**
- **nangate45/jpeg: score +0.00000; WNS -0.0874->-0.0874 ns (d +0.0000); TNS -27.915->-27.915 ns (d +0.000)**
- **Dominant cause:** deep_logic
- **Lesson:** Compound cover compensation retained two rescues on ibex, but unconditional rollback on search-deadline expiry discarded all locally accepted AES and JPEG portfolio edits.
- **Dead end:** Do not expand cover enumeration under a policy that discards the entire portfolio whenever its search deadline expires.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/policy/SetupLegacyPolicy.cc: compound journals retained two ibex cover rescues with neighbour resizing, src/policy/SetupLegacyPolicy.cc: bounded portfolio search allowed JPEG to complete
- **Bad changes:** src/policy/SetupLegacyPolicy.cc: deadline_reached unconditionally prevents final portfolio acceptance, src/policy/SetupLegacyPolicy.cc: query/work-based reward and UCB exploration left pull allocation nearly equal despite unequal productivity, src/policy/SetupLegacyPolicy.cc: first-size-only compensation with at most three neighbour trials retained no AES or JPEG compound moves
- **Files to revisit:** src/policy/SetupLegacyPolicy.cc, src/move/MoveGenerator.cc, src/move/SizeUpGenerator.cc, src/move/BufferGenerator.cc, src/move/CloneGenerator.cc
- **Files to avoid:** src/MoveCommitter.cc

## Iteration 34: rejected · sizing
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** Zero-slack-algorithm delay budgeting with budget-driven joint sizing of the shared worst-endpoint cone as a final polish pass
- **Score:** vs champion -0.00165; vs baseline +0.00367
- **Files planned:** src/move/SizeUpGenerator.cc, src/move/SizeUpGenerator.hh, src/move/SizeUpCandidate.cc, src/move/SizeUpCandidate.hh
- **Files changed:** src/move/SizeUpGenerator.cc
- **Patch scope:** 1 files, +549/-136 lines
- **Verdict reasons:** nangate45/ibex: WNS worse than reference by 0.94% of the period (limit 0.50%); nangate45/ibex: regresses -0.00662 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise; score -0.00165 below required gain +0.00030; new logic never fired on any design (all *_applied counters are 0: it evaluated options but never changed the netlist)
- **nangate45/gcd: score +0.00000; WNS -0.0202->-0.0202 ns (d +0.0000); TNS -0.300->-0.300 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0175->-0.0175 ns (d +0.0000); TNS -0.424->-0.424 ns (d +0.000)**
- **nangate45/ibex: score -0.00662; WNS -0.0176->-0.0361 ns (d -0.0186); TNS -1.463->-3.392 ns (d -1.929)**
- **nangate45/jpeg: score +0.00000; WNS -0.0874->-0.0874 ns (d +0.0000); TNS -27.915->-27.915 ns (d +0.000)**
- **Dominant cause:** deep_logic
- **Lesson:** ZSA selected replacements but committed zero cells in all 12 sweeps, so its sizing hypothesis remains unvalidated and the independent Ibex regression must be isolated first.
- **Dead end:** Repeating whole-cone sizing sweeps without rejection diagnostics produced no committed moves and no champion-relative gain.
- **Recommended next cluster:** setup_strategy
- **Bad changes:** src/rsz/src/move/SizeUpGenerator.cc: measured ZSA budgeting rejected all 12 compound sweeps and committed zero cells., Candidate integration lost 18.569 ps WNS and 1.929277 ns TNS on Ibex versus champion; the responsible mechanism is unproven.
- **Files to revisit:** src/rsz/src/move/SizeUpGenerator.cc, src/rsz/src/move/SizeUpCandidate.cc, src/rsz/src/MoveCommitter.cc, src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/move/SplitLoadGenerator.cc, src/rsz/src/move/CloneGenerator.cc, src/rsz/src/Rebuffer.cc
- **Files to avoid:** src/rsz/src/policy/SetupCritVtSwapPolicy.cc, src/rsz/src/move/VtSwapGenerator.cc

## Iteration 35: rejected · setup_strategy
- **Evidence status:** valid algorithm experiment
- **Hypothesis:** In-tool strategy racer: run complete alternative phase orders from one checkpoint, keep the lexicographically best (DRV, WNS, worst-decile slack, TNS), then apply champion polish once
- **Score:** vs champion +0.00191; vs baseline +0.00475
- **Files planned:** src/Optimizer.cc, src/Optimizer.hh, src/RepairSetupContext.hh
- **Files changed:** src/Optimizer.cc, src/Optimizer.hh, src/MoveCommitter.cc, src/MoveCommitter.hh, HYPOTHESIS.md
- **Patch scope:** 5 files, +559/-139 lines
- **Verdict reasons:** nangate45/jpeg: candidate evaluation failed (timeout); nangate45/dynamic_node: candidate evaluation failed (missing); asap7/riscv32i: candidate evaluation failed (missing); sky130hd/riscv32i: candidate evaluation failed (missing)
- **nangate45/gcd: score +0.00000; WNS -0.0202->-0.0202 ns (d +0.0000); TNS -0.300->-0.300 ns (d +0.000)**
- **nangate45/aes: score +0.00000; WNS -0.0175->-0.0175 ns (d +0.0000); TNS -0.424->-0.424 ns (d +0.000)**
- **nangate45/ibex: score +0.00522; WNS -0.0361->-0.0214 ns (d +0.0148); TNS -3.392->-3.266 ns (d +0.126)**
- **asap7/gcd: score +0.00330; WNS -24.2763->-22.8560 ns (d +1.4203); TNS -61.267->-56.398 ns (d +4.869)**
- **asap7/aes: score +0.00000; WNS -37.3773->-37.3773 ns (d +0.0000); TNS -3215.940->-3215.940 ns (d +0.000)**
- **sky130hd/gcd: score +0.00294; WNS -0.1081->-0.0995 ns (d +0.0086); TNS -1.515->-1.398 ns (d +0.117)**
- **Dominant cause:** slow_slew
- **Lesson:** Measured PARALLEL_EVAL-first mixed ordering improved three of six completed designs, but selection needs a completed incumbent and an end-to-end deadline before transfer can be assessed reliably.
- **Dead end:** Alternatives-first full-pipeline racing with only between-arm watchdog checks timed out on JPEG and produced no timing gain on half the completed designs.
- **Recommended next cluster:** setup_strategy
- **Good changes:** src/rsz/src/Optimizer.cc: measured PARALLEL_EVAL LEGACY CRIT_VT_SWAP selection improved Ibex, ASAP7 GCD, and Sky130HD GCD versus champion, src/rsz/src/MoveCommitter.cc and MoveCommitter.hh: checkpoint/replay reported zero restore mismatches on six completed designs
- **Bad changes:** src/rsz/src/Optimizer.cc: alternatives execute before the incumbent, leaving JPEG without a completed fallback result, src/rsz/src/Optimizer.cc: watchdog does not bound active pipelines, incumbent execution, replay, polish, and reporting together, src/rsz/src/Optimizer.cc: three alternative measurements produced unchanged final timing on Nangate45 GCD, Nangate45 AES, and ASAP7 AES, src/rsz/src/Optimizer.cc: DRV-first ranking and period-scaled WNS ties do not provide strict WNS non-regression
- **Files to revisit:** src/rsz/src/Optimizer.cc, src/rsz/src/Optimizer.hh, src/rsz/src/MoveCommitter.cc, src/rsz/src/MoveCommitter.hh, src/rsz/src/policy/SetupLegacyPolicy.cc, src/rsz/src/policy/SetupParallelEvalPolicy.cc
- **Files to avoid:** src/rsz/src/SkewBudget.cc, src/rsz/src/SequentialTimingEstimator.cc, src/rsz/src/RepairHold.cc
