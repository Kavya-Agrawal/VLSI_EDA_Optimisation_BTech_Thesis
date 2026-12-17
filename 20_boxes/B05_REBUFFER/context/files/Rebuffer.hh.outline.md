# Rebuffer.hh — outline (generated from the original source, 506 lines)

## Includes
- `#include <array>`
- `#include <cstddef>`
- `#include <cstdint>`
- `#include <map>`
- `#include <memory>`
- `#include <optional>`
- `#include <string>`
- `#include <tuple>`
- `#include <vector>`
- `#include "BufferedNet.hh"`
- `#include "OptimizerTypes.hh"`
- `#include "absl/container/flat_hash_map.h"`
- `#include "db_sta/dbNetwork.hh"`
- `#include "db_sta/dbSta.hh"`
- `#include "odb/geom.h"`
- `#include "sta/Delay.hh"`
- `#include "sta/Graph.hh"`
- `#include "sta/Liberty.hh"`
- `#include "sta/MinMax.hh"`
- `#include "sta/NetworkClass.hh"`
- `#include "sta/Path.hh"`
- `#include "sta/Scene.hh"`
- `#include "sta/Transition.hh"`
- `#include "utl/Logger.h"`

## Definitions
- L46: `enum class BufferTreeStageType`
- L54: `struct BufferTreePathStage`
- L66: `struct BufferTreeLoadPath`
- L76: `struct RebufferTreePlan`
- L106: `class Rebuffer : public sta::dbStaState`
