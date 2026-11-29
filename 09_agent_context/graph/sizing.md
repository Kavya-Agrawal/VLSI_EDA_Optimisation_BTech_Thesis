# Graph context for cluster `sizing`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 352 symbols of this cluster, 35 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 23 | 52 | 76 | - | SizeDownFanoutContext, SizeDownFanoutLoadContext, SizeDownFanoutOutputProfile, SizeDownFanoutGenerator::SizeDownFanoutGenerator(), SizeDownFanoutGenerator::generate() |
| 6 | 46 | 222 | buffering(52), setup_strategy(14), drv(2) | EstimateParasitics, ParasiticAnalysisPt, dbNetwork, Logger, ServiceRegistry |
| 45 | 32 | 51 | - | SizeDownFanoutContext, SizeDownFanoutMtGenerator::generate(), SizeDownFanoutMtGenerator::isApplicable(), SizeDownFanoutMtGenerator::prepareInputs(), candidateInputCap() |
| 66 | 30 | 39 | - | OutputSlewArc, DelayEstimatorCache::SlewBiasModelKey::Hash::operator()(), DelayEstimatorCache::clear(), DelayEstimatorCache::getOrSampleSlewBias(), DelayEstimatorCache::makeSlewBiasModelKey() |
| 99 | 23 | 29 | - | DelayEstimatorReporter::EcoJournalScope::EcoJournalScope(), DelayEstimatorReporter::DelayEstimatorReporter(), DelayEstimatorReporter::arrivalAtDriver(), DelayEstimatorReporter::arrivalAtPinName(), DelayEstimatorReporter::dbNetDriver() |
| 102 | 18 | 29 | - | DelayEstimator::chargeMovedLoads(), DelayEstimator::estimate(), DelayEstimator::estimateLoadChange(), DelayEstimator::findArcDelay(), DelayEstimator::findBufferDelay() |
| 119 | 16 | 24 | - | DelayEstimatorReporter::alignSidePathCandidateNames(), DelayEstimatorReporter::buildGoldenStageRows(), DelayEstimatorReporter::buildRebufferCandidateStages(), DelayEstimatorReporter::buildRebufferCurrentStages(), DelayEstimatorReporter::buildRebufferTreePlaceholderRows() |
| 120 | 15 | 24 | - | LRSubproblem::LRSubproblem(), LRSubproblem::applyReplacement(), LRSubproblem::candidateDrcOkSnapshot(), LRSubproblem::computeLeakageScale(), LRSubproblem::downsizeFitsSlackBudget() |
| 126 | 14 | 23 | - | DelayEstimator::buildContext(), buildDelayStageState(), buildDelayStageStateFromPath(), buildSelectedArc(), collectFaninSideLoads() |
| 118 | 11 | 24 | - | Resizer::reportSwappablePins(), SwapPinsMtGenerator::generate(), SwapPinsMtGenerator::isApplicable(), SwapPinsMtGenerator::prepareInputs(), equivalentInputs() |

## Outside symbols this cluster depends on most

| symbol | file | relations | edges |
|---|---|---|---|
| `Pin` | rsz/src/BufferedNet.cc | references | 45 |
| `Scene` | est/src/MakeWireParasitics.h | references | 19 |
| `delayAsString()` | sta_dcalc/Delay.cc | calls | 12 |
| `failReasonName()` | rsz/src/OptimizerTypes.cc | calls | 7 |
| `Logger` | est/src/MakeWireParasitics.h | references | 5 |
| `Parasitics` | est/src/MakeWireParasitics.h | references | 4 |
| `Parasitic` | est/src/MakeWireParasitics.h | references | 4 |
| `findMatchingTimingArc()` | rsz/src/OptimizerTypes.cc | calls | 4 |
| `Edge` | dpl_include/dpl/Opendp.h | references | 2 |
| `matchTimingArc()` | rsz/src/OptimizerTypes.cc | calls | 2 |
| `driveResNoHigherOnBothRf()` | rsz/src/OptimizerTypes.cc | calls | 2 |
| `WireRC` | est/include/est/EstimateParasitics.h | references | 1 |
| `Net` | est/src/MakeWireParasitics.h | references | 1 |
| `dbNetwork` | est/src/MakeWireParasitics.h | references | 1 |
| `latchDataPath()` | rsz/src/OptimizerTypes.cc | calls | 1 |
| `makePathDriverTarget()` | rsz/src/OptimizerTypes.cc | calls | 1 |
| `resolveDriverTarget()` | rsz/src/move/CloneGenerator.cc | calls | 1 |

## Outside code that depends on this cluster (affected by a change here)

| symbol | file | edges |
|---|---|---|
| `estimateBufferTreeWindow()` | rsz/src/DelayEstimatorBufferTree.cc | 4 |
| `BufferedNet::fitsEnvelope()` | rsz/src/BufferedNet.cc | 1 |
| `branchDriverTiming()` | rsz/src/DelayEstimatorBufferTree.cc | 1 |
| `bufferTreeWireDelay()` | rsz/src/DelayEstimatorBufferTree.cc | 1 |
| `estimateSidePathWindow()` | rsz/src/DelayEstimatorBufferTree.cc | 1 |
| `treeStageTiming()` | rsz/src/DelayEstimatorBufferTree.cc | 1 |
| `Resizer::reportSwappablePins()` | rsz/src/Resizer.cc | 1 |
| `TEST()` | rsz/test/cpp/TestDelayEstimatorMt.cc | 1 |
