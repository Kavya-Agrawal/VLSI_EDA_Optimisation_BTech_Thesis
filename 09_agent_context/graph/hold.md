# Graph context for cluster `hold`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 24 symbols of this cluster, 4 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 127 | 12 | 23 | - | RepairHoldPredicate, RepairHold::RepairHold(), RepairHold::bufferHoldDelay(), RepairHold::findHoldBuffer(), RepairHold::findHoldViolations() |
| 11 | 9 | 130 | setup_strategy(27), buffering(19), timing_model(3) | RoutePtEqual, RoutePtHash, Optimizer::Optimizer(), BufferedNet::bufferCount(), BufferedNet::length() |
| 13 | 2 | 108 | buffering(12), sizing(9), drv(7) | AccumulateNetFlatLoadPins, PinConnections, Pin, MoveCandidate::faninSidePins(), MoveTracker::getVisitCount() |
| 128 | 1 | 23 | setup_strategy(8), sizing(2) | RecoverPower::printProgress(), RepairHold::printProgress(), RepairTargetCollector::collectBySlack(), RepairTargetCollector::getEffortDelays(), RepairTargetCollector::getLocalPinTns() |

## Outside symbols this cluster depends on most

| symbol | file | relations | edges |
|---|---|---|---|
| `delayAsString()` | sta_dcalc/Delay.cc | calls | 4 |
| `Pin` | rsz/src/BufferedNet.cc | references | 3 |
| `Edge` | dpl_include/dpl/Opendp.h | references | 1 |
| `.repairHold()` | rsz/test/cpp/TestRepairHold.cc | calls | 1 |

## Outside code that depends on this cluster (affected by a change here)

| symbol | file | edges |
|---|---|---|
