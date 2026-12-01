// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "SplitLoadCandidate.hh"

#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "MoveCandidate.hh"
#include "OptimizerTypes.hh"
#include "db_sta/dbNetwork.hh"
#include "db_sta/dbSta.hh"
#include "odb/db.h"
#include "odb/geom.h"
#include "rsz/Resizer.hh"
#include "sta/Liberty.hh"
#include "sta/Network.hh"
#include "sta/NetworkClass.hh"
#include "utl/Logger.h"

namespace rsz {

using utl::RSZ;

SplitLoadCandidate::SplitLoadCandidate(Resizer& resizer,
                                       const Target& target,
                                       sta::Net* drvr_net,
                                       sta::LibertyCell* buffer_cell,
                                       const odb::Point& drvr_loc,
                                       std::unique_ptr<sta::PinSet> load_pins)
    : MoveCandidate(resizer, target),
      drvr_net_(drvr_net),
      buffer_cell_(buffer_cell),
      drvr_loc_(drvr_loc),
      load_pins_(std::move(load_pins))
{
}

SplitLoadCandidate::SplitLoadCandidate(
    Resizer& resizer,
    const Target& target,
    sta::Net* drvr_net,
    sta::LibertyCell* buffer_cell,
    std::vector<std::vector<sta::Pin*>> clusters,
    std::vector<odb::Point> cluster_locs,
    FanoutDecompStats* decomp_stats)
    : MoveCandidate(resizer, target),
      drvr_net_(drvr_net),
      buffer_cell_(buffer_cell),
      clusters_(std::move(clusters)),
      cluster_locs_(std::move(cluster_locs)),
      decomp_stats_(decomp_stats)
{
}

SplitLoadCandidate::~SplitLoadCandidate() = default;

MoveResult SplitLoadCandidate::apply()
{
  if (!clusters_.empty()) {
    return applyDecompTree();
  }
  return applySplitBuffer();
}

MoveResult SplitLoadCandidate::applyDecompTree()
{
  // Each cluster gets its own buffer at the cluster centroid, so the driver
  // sees ~sqrt(fanout) buffer input pins instead of every sink pin.  All
  // insertions go through Resizer::insertBufferBeforeLoads and are therefore
  // journaled and undone together with the rest of the endpoint pass.
  std::vector<sta::Instance*> buffers;
  std::vector<std::string> names;
  for (size_t i = 0; i < clusters_.size(); ++i) {
    sta::PinSet loads(resizer_.network());
    for (sta::Pin* pin : clusters_[i]) {
      loads.insert(pin);
    }
    sta::Instance* buffer
        = resizer_.insertBufferBeforeLoads(drvr_net_,
                                           &loads,
                                           buffer_cell_,
                                           &cluster_locs_[i],
                                           "decomp",
                                           nullptr,
                                           odb::dbNameUniquifyType::IF_NEEDED);
    if (buffer == nullptr) {
      continue;
    }
    // Buffer strength from the measured load and slew of the cluster net.
    static_cast<void>(resizeInsertedBuffer(buffer));
    invalidateAffectedParasitics(buffer);
    buffers.push_back(buffer);
    odb::dbInst* db_inst = resizer_.dbNetwork()->staToDb(buffer);
    if (db_inst != nullptr) {
      names.push_back(db_inst->getName());
    }
  }

  if (buffers.empty()) {
    debugPrint(resizer_.logger(),
               RSZ,
               "split_load_move",
               2,
               "REJECT DecompTree {}: Couldn't insert buffers",
               resizer_.network()->pathName(target_.driver_pin));
    return rejectedMove();
  }

  debugPrint(resizer_.logger(),
             RSZ,
             "split_load_move",
             1,
             "ACCEPT DecompTree {}: {} cluster buffers",
             resizer_.network()->pathName(target_.driver_pin),
             buffers.size());

  if (decomp_stats_ != nullptr) {
    ++decomp_stats_->trees_committed;
    decomp_stats_->buffers_inserted += static_cast<int64_t>(buffers.size());
    decomp_stats_->tree_buffers.push_back(std::move(names));
  }

  const int count = static_cast<int>(buffers.size());
  return {
      .accepted = true,
      .type = MoveType::kSplitLoad,
      .move_count = count,
      .touched_instances = std::move(buffers),
  };
}

int SplitLoadCandidate::resizeInsertedBuffer(sta::Instance* buffer) const
{
  sta::LibertyPort *input, *output;
  buffer_cell_->bufferPorts(input, output);
  sta::Pin* buffer_out_pin = resizer_.network()->findPin(buffer, output);
  return resizer_.resizeToTargetSlew(buffer_out_pin);
}

void SplitLoadCandidate::invalidateAffectedParasitics(
    sta::Instance* buffer) const
{
  sta::LibertyPort *input, *output;
  buffer_cell_->bufferPorts(input, output);
  sta::Pin* buffer_out_pin = resizer_.network()->findPin(buffer, output);
  resizer_.invalidateParasitics(drvr_net_);
  resizer_.invalidateParasitics(resizer_.network()->net(buffer_out_pin));
}

MoveResult SplitLoadCandidate::applySplitBuffer()
{
  sta::Instance* buffer
      = resizer_.insertBufferBeforeLoads(drvr_net_,
                                         load_pins_.get(),
                                         buffer_cell_,
                                         &drvr_loc_,
                                         "split",
                                         nullptr,
                                         odb::dbNameUniquifyType::IF_NEEDED);
  if (buffer == nullptr) {
    debugPrint(resizer_.logger(),
               RSZ,
               "split_load_move",
               2,
               "REJECT SplitLoadMove {}: Couldn't insert buffer",
               resizer_.network()->pathName(target_.driver_pin));
    return rejectedMove();
  }

  debugPrint(resizer_.logger(),
             RSZ,
             "split_load_move",
             1,
             "ACCEPT SplitLoadMove {}: Inserted buffer {}",
             resizer_.network()->pathName(target_.driver_pin),
             resizer_.network()->pathName(buffer));

  static_cast<void>(resizeInsertedBuffer(buffer));
  invalidateAffectedParasitics(buffer);

  return {
      .accepted = true,
      .type = MoveType::kSplitLoad,
      .move_count = 1,
      .touched_instances = {buffer},
  };
}

}  // namespace rsz
