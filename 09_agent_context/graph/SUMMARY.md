# Graph summary per cluster

- **setup_strategy**: 619 symbols in 48 graph communities (main: 16, 24, 21); leans on Pin, delayAsString, Scene, PinInfo, .repairPath, .add; shares communities with buffering
- **sizing**: 352 symbols in 35 graph communities (main: 23, 6, 45); leans on Pin, Scene, delayAsString, failReasonName, Logger, Parasitics; shares communities with buffering, setup_strategy, drv
- **buffering**: 293 symbols in 27 graph communities (main: 12, 6, 81); leans on Scene, Logger, delayAsString, SteinerTree, Net, failReasonName; shares communities with sizing, setup_strategy, hold
- **hold**: 24 symbols in 4 graph communities (main: 127, 11, 13); leans on delayAsString, Pin, Edge, .repairHold; shares communities with setup_strategy, buffering, sizing
- **drv**: 47 symbols in 7 graph communities (main: 62, 184, 13); leans on Pin, Scene, Net, delayAsString; shares communities with buffering, setup_strategy, sizing
- **timing_model**: 85 symbols in 5 graph communities (main: 26, 79, 172); leans on WireRC, lookupArcDelayAndSlew, makeEstimate, Scene, wireElmoreDelay, estimateReceiverInputSlew; shares communities with setup_strategy, buffering, hold
