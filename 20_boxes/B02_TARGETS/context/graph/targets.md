# Graph context for cluster `targets`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 87 symbols of this cluster, 2 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 16 | 80 | 96 | - | RepairTargetCollector::RepairTargetCollector(), RepairTargetCollector::advanceToNextEndpoint(), RepairTargetCollector::checkStartpointCache(), RepairTargetCollector::clearConsideredPins(), RepairTargetCollector::clearWnsVisitedEndpoints() |
| 128 | 7 | 23 | - | RecoverPower::printProgress(), RepairHold::printProgress(), RepairTargetCollector::collectBySlack(), RepairTargetCollector::getEffortDelays(), RepairTargetCollector::getLocalPinTns() |

## Outside symbols this cluster depends on most

| symbol | file | relations | edges |
|---|---|---|---|
| `Pin` | rsz/src/BufferedNet.cc | references | 33 |
| `delayAsString()` | sta_dcalc/Delay.cc | calls | 15 |
| `visitLatchFaninSegments()` | rsz/src/OptimizerTypes.cc | calls | 2 |
| `makePathDriverTarget()` | rsz/src/OptimizerTypes.cc | calls | 1 |

## Outside code that depends on this cluster (affected by a change here)

| symbol | file | edges |
|---|---|---|
| `TEST_F()` | sta_search/test/cpp/TestSearchStaDesign.cc | 1 |
