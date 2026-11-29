# Graph context for cluster `setup_strategy`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 619 symbols of this cluster, 48 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 16 | 80 | 96 | - | RepairTargetCollector::RepairTargetCollector(), RepairTargetCollector::advanceToNextEndpoint(), RepairTargetCollector::checkStartpointCache(), RepairTargetCollector::clearConsideredPins(), RepairTargetCollector::clearWnsVisitedEndpoints() |
| 24 | 54 | 75 | - | EndpointPaths, RepairSetupAnalysisReport::RepairSetupAnalysisReport(), RepairSetupAnalysisReport::beginMove(), RepairSetupAnalysisReport::classify(), RepairSetupAnalysisReport::dumpSnapshot() |
| 21 | 49 | 82 | buffering(5) | BoundingBox, RepairSetupProfiler::RepairSetupProfiler(), RepairSetupMoveSampler::pinSlack(), RepairSetupMoveSampler::sample(), RepairSetupMoveSampler::targetNetPins() |
| 41 | 43 | 53 | - | SetupParallelEvalPolicy::SetupParallelEvalPolicy(), SetupParallelEvalPolicy::acceptsBatch(), SetupParallelEvalPolicy::adaptiveBatchSize(), SetupParallelEvalPolicy::analyzeBottlenecks(), SetupParallelEvalPolicy::applyStopRules() |
| 52 | 33 | 46 | - | MissTabu::addTabu(), MissTabu::expire(), MissTabu::hasEntry(), MissTabu::isExcluded(), MissTabu::isTabu() |
| 11 | 27 | 130 | buffering(19), hold(9), timing_model(3) | RoutePtEqual, RoutePtHash, Optimizer::Optimizer(), BufferedNet::bufferCount(), BufferedNet::length() |
| 91 | 26 | 33 | - | MoveTracker::MoveTracker(), MoveTracker::beginJournal(), MoveTracker::captureInitialSlackDistribution(), MoveTracker::captureOriginalEndpointSlack(), MoveTracker::capturePrePhaseSlack() |
| 111 | 25 | 27 | - | MoveCommitter::MoveCommitter(), MoveCommitter::acceptPendingMoves(), MoveCommitter::beginEcoJournal(), MoveCommitter::beginJournal(), MoveCommitter::canManageJournal() |
| 70 | 23 | 38 | - | PathGroupFilter::PathGroupFilter(), PathGroupFilter::endpointInGroup(), PathGroupFilter::endpointKind(), PathGroupFilter::findWorstSlackPath(), PathGroupFilter::groupEndpointSlacks() |
| 88 | 21 | 33 | - | TestSizeUpGenerator, SetupLegacyBase::SetupLegacyBase(), SetupLegacyBase::acceptEndpointState(), SetupLegacyBase::activateMoveSequence(), SetupLegacyBase::buildMainMoveSequence() |

## Outside symbols this cluster depends on most

| symbol | file | relations | edges |
|---|---|---|---|
| `Pin` | rsz/src/BufferedNet.cc | references | 74 |
| `delayAsString()` | sta_dcalc/Delay.cc | calls | 26 |
| `Scene` | est/src/MakeWireParasitics.h | references | 3 |
| `PinInfo` | dbSta_src/dbNetwork.cc | calls | 3 |
| `.repairPath()` | rsz/test/cpp/TestResizer.cc | calls | 3 |
| `.add()` | rsz/src/move/SplitLoadMtGenerator.cc | calls | 3 |
| `Edge` | dpl_include/dpl/Opendp.h | references | 2 |
| `dbNetwork` | est/src/MakeWireParasitics.h | references | 2 |
| `EstimateParasitics` | est/include/est/EstimateParasitics.h | references | 1 |

## Outside code that depends on this cluster (affected by a change here)

| symbol | file | edges |
|---|---|---|
| `TEST_F()` | rsz/test/cpp/TestDelayEstimatorMt.cc | 4 |
| `lookupArcDelayAndSlewForArc()` | rsz/src/DelayEstimator.cc | 2 |
| `TEST_F()` | rsz/test/cpp/TestCellSwapMt.cc | 2 |
| `TEST_F()` | rsz/test/cpp/TestParallelEvalPolicy.cc | 2 |
| `TEST_F()` | sta_search/test/cpp/TestSearchStaDesign.cc | 1 |
| `dbNetwork::findPin()` | dbSta_src/dbNetwork.cc | 1 |
| `dbSdcNetwork::findPin()` | dbSta_src/dbSdcNetwork.cc | 1 |
| `buildSelectedArc()` | rsz/src/DelayEstimator.cc | 1 |
| `findCellTimingArcLike()` | rsz/src/DelayEstimator.cc | 1 |
| `includeLatchFaninStages()` | rsz/src/DelayEstimator.cc | 1 |
| `DelayEstimatorReporter::buildGoldenStageRow()` | rsz/src/DelayEstimatorReporter.cc | 1 |
| `DelayEstimatorReporter::findWorstTargetForInstance()` | rsz/src/DelayEstimatorReporter.cc | 1 |
| `DelayEstimatorReporter::pickWorstArc()` | rsz/src/DelayEstimatorReporter.cc | 1 |
| `DelayEstimatorReporter::printRebufferSummary()` | rsz/src/DelayEstimatorReporter.cc | 1 |
| `DelayEstimatorReporter::printSummary()` | rsz/src/DelayEstimatorReporter.cc | 1 |
