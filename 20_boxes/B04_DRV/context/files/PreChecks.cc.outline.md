# PreChecks.cc — outline (generated from the original source, 179 lines)

## Includes
- `#include "PreChecks.hh"`
- `#include <algorithm>`
- `#include <memory>`
- `#include <string>`
- `#include "db_sta/dbNetwork.hh"`
- `#include "db_sta/dbSta.hh"`
- `#include "rsz/Resizer.hh"`
- `#include "sta/Delay.hh"`
- `#include "sta/Liberty.hh"`
- `#include "sta/LibertyClass.hh"`
- `#include "sta/MinMax.hh"`
- `#include "sta/Mode.hh"`
- `#include "sta/NetworkClass.hh"`
- `#include "sta/Scene.hh"`
- `#include "sta/Sdc.hh"`
- `#include "sta/Transition.hh"`
- `#include "sta/Units.hh"`
- `#include "utl/Logger.h"`

## Definitions
- L34: `PreChecks::PreChecks(Resizer* resizer) : resizer_(resizer)`
- L40: `void PreChecks::checkSlewLimit(const sta::Pin* load_pin,`
- L118: `void PreChecks::checkCapLimit(const sta::Pin* drvr_pin)`
