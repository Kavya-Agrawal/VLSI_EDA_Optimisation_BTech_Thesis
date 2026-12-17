# Graph context for cluster `drv`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 47 symbols of this cluster, 7 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 62 | 18 | 39 | - | RepairDesign::RepairDesign(), ProgressReporter::ProgressReporter(), ProgressReporter::areaGrowthPercent(), ProgressReporter::designArea(), ProgressReporter::printFinal() |
| 184 | 11 | 16 | - | LoadRegion::LoadRegion(), RepairDesign::findBbox(), RepairDesign::findClosedPinLoc(), RepairDesign::findLoads(), RepairDesign::makeFanoutRepeater() |
| 13 | 7 | 108 | - | AccumulateNetFlatLoadPins, PinConnections, Pin, MoveCandidate::faninSidePins(), MoveTracker::getVisitCount() |
| 14 | 4 | 107 | - | Scene, DelayNoise::DelayNoise(), PreChecks::checkSlewLimit(), Rebuffer::initForPlanning(), Rebuffer::initOnCorner() |
| 37 | 3 | 56 | - | TestEstimateParasitics, Net, SplitLoadCandidate::SplitLoadCandidate(), EstimateParasitics::net2Pins(), DelayEstimatorReporter::netDriver() |
| 6 | 2 | 222 | - | EstimateParasitics, ParasiticAnalysisPt, dbNetwork, Logger, ServiceRegistry |
| 340 | 2 | 4 | - | RepairDesign::findSlewLoadCap(), RepairDesign::gateSlewDiff(), LibertyPort, MinMax |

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
