// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#pragma once

#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "MoveCandidate.hh"
#include "OptimizerTypes.hh"
#include "odb/geom.h"
#include "rsz/Resizer.hh"
#include "sta/NetworkClass.hh"

namespace sta {
class LibertyCell;
}  // namespace sta

namespace rsz {

// Counters of the slack-gap k-way shielding logic, shared between the
// SplitLoadGenerator and the candidates it creates.
struct KwayShieldStats
{
  int64_t targets_examined{0};
  int64_t plans_feasible{0};
  int64_t plans_k2plus{0};
  int64_t plans_regq{0};
  int64_t partition_differs_stock{0};
  int64_t stock_fallback{0};
  int64_t candidates_applied_moves{0};
  int64_t buffers_inserted{0};
  // Inserted shield buffers by instance path name -> (k >= 2, register Q).
  // Checked against the final netlist to count buffers that were kept.
  struct Inserted
  {
    bool k2plus{false};
    bool regq{false};
  };
  std::map<std::string, Inserted> inserted;
};

// One shielded group: loads moved behind one buffer of buffer_cell at loc.
struct ShieldGroup
{
  sta::LibertyCell* buffer_cell{nullptr};
  odb::Point loc;
  std::unique_ptr<sta::PinSet> load_pins;
};

// Candidate that inserts one buffer per shield group on the driver net and
// rewires each selected load subset to its buffer output.
//
// Unlike BufferCandidate (which uses the Rebuffer engine), SplitLoad
// performs a simpler insertion: it creates one buffer per group, reconnects
// the group's load pins to the buffer output, and then resizes the inserted
// buffer to the target slew.  Single-threaded only.
class SplitLoadCandidate : public MoveCandidate
{
 public:
  // === Construction =========================================================
  SplitLoadCandidate(Resizer& resizer,
                     const Target& target,
                     sta::Net* drvr_net,
                     sta::LibertyCell* buffer_cell,
                     const odb::Point& drvr_loc,
                     std::unique_ptr<sta::PinSet> load_pins);
  // k-way shielding: one buffer per group.  Stats may be null.
  SplitLoadCandidate(Resizer& resizer,
                     const Target& target,
                     sta::Net* drvr_net,
                     std::vector<ShieldGroup> groups,
                     bool regq_driver,
                     std::shared_ptr<KwayShieldStats> stats);
  ~SplitLoadCandidate() override;

  // === MoveCandidate API ====================================================
  MoveResult apply() override;
  MoveType type() const override { return MoveType::kSplitLoad; }

 private:
  // === Split-buffer application helpers ====================================
  int resizeInsertedBuffer(sta::Instance* buffer,
                           sta::LibertyCell* buffer_cell) const;
  void invalidateAffectedParasitics(sta::Instance* buffer,
                                    sta::LibertyCell* buffer_cell) const;
  MoveResult applySplitBuffer();

  // === Candidate state ======================================================
  sta::Net* drvr_net_{nullptr};
  std::vector<ShieldGroup> groups_;
  bool kway_{false};
  bool regq_driver_{false};
  std::shared_ptr<KwayShieldStats> stats_;
};

}  // namespace rsz
