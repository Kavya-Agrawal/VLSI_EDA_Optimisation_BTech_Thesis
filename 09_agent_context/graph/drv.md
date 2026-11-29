# Graph context for cluster `drv`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 47 symbols of this cluster, 7 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 62 | 18 | 39 | setup_strategy(7) | RepairDesign::RepairDesign(), ProgressReporter::ProgressReporter(), ProgressReporter::areaGrowthPercent(), ProgressReporter::designArea(), ProgressReporter::printFinal() |
| 184 | 11 | 16 | - | LoadRegion::LoadRegion(), RepairDesign::findBbox(), RepairDesign::findClosedPinLoc(), RepairDesign::findLoads(), RepairDesign::makeFanoutRepeater() |
| 13 | 7 | 108 | buffering(12), sizing(9), setup_strategy(5) | AccumulateNetFlatLoadPins, PinConnections, Pin, MoveCandidate::faninSidePins(), MoveTracker::getVisitCount() |
| 14 | 4 | 107 | buffering(3) | Scene, DelayNoise::DelayNoise(), PreChecks::checkSlewLimit(), Rebuffer::initForPlanning(), Rebuffer::initOnCorner() |
| 37 | 3 | 56 | buffering(2), sizing(1) | TestEstimateParasitics, Net, SplitLoadCandidate::SplitLoadCandidate(), EstimateParasitics::net2Pins(), DelayEstimatorReporter::netDriver() |
| 340 | 2 | 4 | - | RepairDesign::findSlewLoadCap(), RepairDesign::gateSlewDiff(), LibertyPort, MinMax |
| 6 | 2 | 222 | buffering(52), sizing(46), setup_strategy(14) | EstimateParasitics, ParasiticAnalysisPt, dbNetwork, Logger, ServiceRegistry |

## Outside symbols this cluster depends on most

| symbol | file | relations | edges |
|---|---|---|---|
| `Pin` | rsz/src/BufferedNet.cc | references | 15 |
| `Scene` | est/src/MakeWireParasitics.h | references | 10 |
| `Net` | est/src/MakeWireParasitics.h | references | 5 |
| `delayAsString()` | sta_dcalc/Delay.cc | calls | 4 |

## Outside code that depends on this cluster (affected by a change here)

| symbol | file | edges |
|---|---|---|
