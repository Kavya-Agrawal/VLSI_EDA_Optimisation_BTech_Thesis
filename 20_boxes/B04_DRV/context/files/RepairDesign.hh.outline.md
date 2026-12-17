# RepairDesign.hh — outline (generated from the original source, 286 lines)

## Includes
- `#include <memory>`
- `#include <optional>`
- `#include <vector>`
- `#include "BufferedNet.hh"`
- `#include "PreChecks.hh"`
- `#include "db_sta/dbNetwork.hh"`
- `#include "db_sta/dbSta.hh"`
- `#include "est/EstimateParasitics.h"`
- `#include "odb/geom.h"`
- `#include "rsz/Resizer.hh"`
- `#include "sta/Delay.hh"`
- `#include "sta/Graph.hh"`
- `#include "sta/GraphClass.hh"`
- `#include "sta/Liberty.hh"`
- `#include "sta/LibertyClass.hh"`
- `#include "sta/MinMax.hh"`
- `#include "sta/NetworkClass.hh"`
- `#include "sta/Scene.hh"`
- `#include "sta/TimingArc.hh"`
- `#include "utl/Logger.h"`

## Definitions
- L38: `class LoadRegion`
- L49: `class RepairDesign : sta::dbStaState`
