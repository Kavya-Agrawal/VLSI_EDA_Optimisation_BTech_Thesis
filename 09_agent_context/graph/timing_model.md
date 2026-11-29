# Graph context for cluster `timing_model`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 85 symbols of this cluster, 5 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 26 | 47 | 73 | - | PreparedSetupHoldCheck, PreparedInputTiming, SequentialTimingEstimator::PreparedFlipFlopTiming, SetupHoldCheckCollector, SequentialTimingEstimator::SequentialTimingEstimator() |
| 79 | 24 | 35 | - | BranchTimingCacheNode, BranchTiming, DelayEstimator::estimateBufferTreeWithSidePaths(), boundBufferTreeDownstreamStageDelay(), branchDriverTiming() |
| 172 | 10 | 17 | - | LpHandles, SkewLPSolver::SkewLPSolver(), SkewLPSolver::addHoldEdge(), SkewLPSolver::addSetupEdge(), SkewLPSolver::solve() |
| 11 | 3 | 130 | setup_strategy(27), buffering(19), hold(9) | RoutePtEqual, RoutePtHash, Optimizer::Optimizer(), BufferedNet::bufferCount(), BufferedNet::length() |
| 170 | 1 | 17 | sizing(1) | WireRC, ParasiticsCapacitance, ParasiticsResistance, wireElmoreDelay(), bufferTreeWireDelay() |

## Outside symbols this cluster depends on most

| symbol | file | relations | edges |
|---|---|---|---|
| `WireRC` | est/include/est/EstimateParasitics.h | references | 2 |
| `lookupArcDelayAndSlew()` | rsz/src/DelayEstimator.cc | calls | 2 |
| `makeEstimate()` | rsz/src/DelayEstimator.cc | calls | 2 |
| `Scene` | est/src/MakeWireParasitics.h | references | 1 |
| `wireElmoreDelay()` | rsz/src/DelayEstimator.cc | calls | 1 |
| `estimateReceiverInputSlew()` | rsz/src/DelayEstimator.cc | calls | 1 |
| `estimateOutputSlew()` | rsz/src/DelayEstimator.cc | calls | 1 |
| `lookupBufferDelayAndSlew()` | rsz/src/DelayEstimator.cc | calls | 1 |
| `findMatchingTimingArc()` | rsz/src/OptimizerTypes.cc | calls | 1 |

## Outside code that depends on this cluster (affected by a change here)

| symbol | file | edges |
|---|---|---|
| `ArnoldiReduce::getRC()` | sta_dcalc/ArnoldiReduce.cc | 1 |
| `PrimaDelayCalc::stampCapacitors()` | sta_dcalc/PrimaDelayCalc.cc | 1 |
