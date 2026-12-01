// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#pragma once

#include <cstdint>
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

// Run statistics of the balanced fanout-tree decomposition, shared by the
// SplitLoadGenerator and the decomposition candidates it creates.  The
// generator reports them (RSZ_EVOLVE lines) when it is destroyed.
struct FanoutDecompStats
{
  int64_t examined{0};      // drivers whose sink-slack spread was measured
  int64_t equicritical{0};  // drivers routed to decomposition (stock: split)
  int64_t trees_committed{0};
  int64_t buffers_inserted{0};
  // Names of the inserted buffers per committed tree; a tree whose buffers
  // still exist at report time was kept (not rolled back by a journal).
  std::vector<std::vector<std::string>> tree_buffers;
};

// Candidate that inserts one buffer on the driver net and rewires a selected
// load subset to the buffer output.
//
// Unlike BufferCandidate (which uses the Rebuffer engine), SplitLoad
// performs a simpler insertion: it creates one buffer at drvr_loc_, reconnects
// the load pins in load_pins_ to the buffer output, and then optionally
// resizes the inserted buffer.  Useful for high-fanout nets where the full
// Rebuffer tree-search is too expensive.  Single-threaded only.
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
  // Balanced fanout-tree decomposition: every cluster in `clusters` is moved
  // behind its own buffer placed at `cluster_locs[i]`.
  SplitLoadCandidate(Resizer& resizer,
                     const Target& target,
                     sta::Net* drvr_net,
                     sta::LibertyCell* buffer_cell,
                     std::vector<std::vector<sta::Pin*>> clusters,
                     std::vector<odb::Point> cluster_locs,
                     FanoutDecompStats* decomp_stats);
  ~SplitLoadCandidate() override;

  // === MoveCandidate API ====================================================
  MoveResult apply() override;
  MoveType type() const override { return MoveType::kSplitLoad; }

 private:
  // === Split-buffer application helpers ====================================
  int resizeInsertedBuffer(sta::Instance* buffer) const;
  void invalidateAffectedParasitics(sta::Instance* buffer) const;
  MoveResult applySplitBuffer();
  MoveResult applyDecompTree();

  // === Candidate state ======================================================
  sta::Net* drvr_net_{nullptr};
  sta::LibertyCell* buffer_cell_{nullptr};
  odb::Point drvr_loc_;
  std::unique_ptr<sta::PinSet> load_pins_;
  std::vector<std::vector<sta::Pin*>> clusters_;
  std::vector<odb::Point> cluster_locs_;
  FanoutDecompStats* decomp_stats_{nullptr};
};

}  // namespace rsz
