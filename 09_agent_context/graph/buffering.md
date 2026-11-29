# Graph context for cluster `buffering`

Generated from Graphify (`08_graphify/rsz_focus/graphify-out/graph.json`): 293 symbols of this cluster, 27 communities. Query more with `graphify explain "<symbol>" --graph "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis/08_graphify/rsz_focus/graphify-out/graph.json"`.

## Communities this cluster lives in

| community | cluster symbols | community size | other clusters in it | representative symbols |
|---|---|---|---|---|
| 12 | 84 | 109 | - | Rebuffer::Rebuffer(), BufferTreeLoadPath::hasBufferAfter(), Rebuffer::BufferDelayKeyHash::operator()(), Rebuffer::addWire(), Rebuffer::annotateArrivalDelays() |
| 6 | 52 | 222 | sizing(46), setup_strategy(14), drv(2) | EstimateParasitics, ParasiticAnalysisPt, dbNetwork, Logger, ServiceRegistry |
| 81 | 25 | 35 | - | UnbufferSelectionContext, UnbufferMtGenerator::generate(), UnbufferMtGenerator::isApplicable(), UnbufferMtGenerator::prepareInputs(), estimateRemovalGain() |
| 80 | 23 | 35 | - | UnbufferSelectionContext, UnbufferGenerator::generate(), isEligible(), loadExpandedPath(), passesCapGuard() |
| 11 | 19 | 130 | setup_strategy(27), hold(9), timing_model(3) | RoutePtEqual, RoutePtHash, Optimizer::Optimizer(), BufferedNet::bufferCount(), BufferedNet::length() |
| 166 | 12 | 17 | - | BufferedNet::BufferedNet(), BufferedNet::reportTree(), BufferedNet::to_string(), BufferedNet::viaResistance(), BufferedNet::wireRC() |
| 13 | 12 | 108 | sizing(9), drv(7), setup_strategy(5) | AccumulateNetFlatLoadPins, PinConnections, Pin, MoveCandidate::faninSidePins(), MoveTracker::getVisitCount() |
| 174 | 8 | 17 | - | RebufferMtGenerator::addTreePlanCandidates(), RebufferMtGenerator::collectLoadTiming(), RebufferMtGenerator::generate(), RebufferMtGenerator::isApplicable(), RebufferMtGenerator::makeTreePlans() |
| 193 | 8 | 15 | - | Resizer::makeBufferedNet(), Resizer::makeBufferedNetSteiner(), Resizer::makeBufferedNetSteinerOverBnets(), Resizer::stitchTrees(), makeBufferedNetFromTree() |
| 148 | 7 | 20 | sizing(1) | CloneGenerator::generate(), SizeUpMatchGenerator::generate(), chooseCloneCell(), collectFanoutSlacks(), computeCloneLocation() |

## Outside symbols this cluster depends on most

| symbol | file | relations | edges |
|---|---|---|---|
| `Scene` | est/src/MakeWireParasitics.h | references | 17 |
| `Logger` | est/src/MakeWireParasitics.h | references | 5 |
| `delayAsString()` | sta_dcalc/Delay.cc | calls | 5 |
| `SteinerTree` | est/include/est/SteinerTree.h | references | 4 |
| `Net` | est/src/MakeWireParasitics.h | references | 3 |
| `failReasonName()` | rsz/src/OptimizerTypes.cc | calls | 3 |
| `dbNetwork` | est/src/MakeWireParasitics.h | references | 2 |
| `.slack()` | sta_search/Sta.cc | calls | 2 |
| `EstimateParasitics` | est/include/est/EstimateParasitics.h | references | 2 |
| `cap` | rsz/src/move/SizeDownFanoutMtGenerator.cc | calls | 1 |

## Outside code that depends on this cluster (affected by a change here)

| symbol | file | edges |
|---|---|---|
| `Properties::getProperty()` | sta_search/Property.cc | 3 |
| `Resizer::estimateSlewsAfterBufferRemoval()` | rsz/src/Resizer.cc | 2 |
| `dbNetwork::connect()` | dbSta_src/dbNetwork.cc | 2 |
| `dbNetwork::direction()` | dbSta_src/dbNetwork.cc | 2 |
| `dbNetwork::findPin()` | dbSta_src/dbNetwork.cc | 2 |
| `dbNetwork::id()` | dbSta_src/dbNetwork.cc | 2 |
| `dbNetwork::libertyPort()` | dbSta_src/dbNetwork.cc | 2 |
| `dbNetwork::makePin()` | dbSta_src/dbNetwork.cc | 2 |
| `dbNetwork::port()` | dbSta_src/dbNetwork.cc | 2 |
| `dbNetwork::staToDb()` | dbSta_src/dbNetwork.cc | 2 |
| `PropertyValue::PropertyValue()` | sta_search/Property.cc | 2 |
| `Sim::functionSense()` | sta_search/Sim.cc | 2 |
| `Sta::delaysInvalidFrom()` | sta_search/Sta.cc | 2 |
| `Sta::delaysInvalidFromFanin()` | sta_search/Sta.cc | 2 |
| `Sta::disable()` | sta_search/Sta.cc | 2 |
