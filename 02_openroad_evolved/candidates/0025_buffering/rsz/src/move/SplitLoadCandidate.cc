// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "SplitLoadCandidate.hh"

#include <memory>
#include <utility>
#include <vector>

#include "MoveCandidate.hh"
#include "OptimizerTypes.hh"
#include "db_sta/dbSta.hh"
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
    : MoveCandidate(resizer, target), drvr_net_(drvr_net)
{
  ShieldGroup group;
  group.buffer_cell = buffer_cell;
  group.loc = drvr_loc;
  group.load_pins = std::move(load_pins);
  groups_.push_back(std::move(group));
}

SplitLoadCandidate::SplitLoadCandidate(Resizer& resizer,
                                       const Target& target,
                                       sta::Net* drvr_net,
                                       std::vector<ShieldGroup> groups,
                                       const bool regq_driver,
                                       std::shared_ptr<KwayShieldStats> stats)
    : MoveCandidate(resizer, target),
      drvr_net_(drvr_net),
      groups_(std::move(groups)),
      kway_(true),
      regq_driver_(regq_driver),
      stats_(std::move(stats))
{
}

SplitLoadCandidate::~SplitLoadCandidate() = default;

MoveResult SplitLoadCandidate::apply()
{
  return applySplitBuffer();
}

int SplitLoadCandidate::resizeInsertedBuffer(
    sta::Instance* buffer,
    sta::LibertyCell* buffer_cell) const
{
  sta::LibertyPort *input, *output;
  buffer_cell->bufferPorts(input, output);
  sta::Pin* buffer_out_pin = resizer_.network()->findPin(buffer, output);
  return resizer_.resizeToTargetSlew(buffer_out_pin);
}

void SplitLoadCandidate::invalidateAffectedParasitics(
    sta::Instance* buffer,
    sta::LibertyCell* buffer_cell) const
{
  sta::LibertyPort *input, *output;
  buffer_cell->bufferPorts(input, output);
  sta::Pin* buffer_out_pin = resizer_.network()->findPin(buffer, output);
  resizer_.invalidateParasitics(drvr_net_);
  if (buffer_out_pin != nullptr) {
    resizer_.invalidateParasitics(resizer_.network()->net(buffer_out_pin));
  }
}

MoveResult SplitLoadCandidate::applySplitBuffer()
{
  std::vector<sta::Instance*> inserted;
  const bool k2plus = groups_.size() >= 2;
  for (ShieldGroup& group : groups_) {
    if (group.load_pins == nullptr || group.load_pins->empty()
        || group.buffer_cell == nullptr) {
      continue;
    }
    sta::Instance* buffer = resizer_.insertBufferBeforeLoads(
        drvr_net_,
        group.load_pins.get(),
        group.buffer_cell,
        &group.loc,
        kway_ ? "shield" : "split",
        nullptr,
        odb::dbNameUniquifyType::IF_NEEDED);
    if (buffer == nullptr) {
      debugPrint(resizer_.logger(),
                 RSZ,
                 "split_load_move",
                 2,
                 "REJECT SplitLoadMove {}: Couldn't insert buffer",
                 resizer_.network()->pathName(target_.driver_pin));
      continue;
    }

    debugPrint(resizer_.logger(),
               RSZ,
               "split_load_move",
               1,
               "ACCEPT SplitLoadMove {}: Inserted buffer {}",
               resizer_.network()->pathName(target_.driver_pin),
               resizer_.network()->pathName(buffer));

    // resizeToTargetSlew may swap the master; the ports keep their names.
    sta::LibertyCell* cell = group.buffer_cell;
    static_cast<void>(resizeInsertedBuffer(buffer, cell));
    invalidateAffectedParasitics(buffer, cell);
    inserted.push_back(buffer);
    if (stats_ != nullptr) {
      ++stats_->buffers_inserted;
      stats_->inserted[resizer_.network()->pathName(buffer)]
          = {.k2plus = k2plus, .regq = regq_driver_};
    }
  }

  if (inserted.empty()) {
    return rejectedMove();
  }
  if (stats_ != nullptr) {
    ++stats_->candidates_applied_moves;
  }

  return {
      .accepted = true,
      .type = MoveType::kSplitLoad,
      .move_count = static_cast<int>(inserted.size()),
      .touched_instances = inserted,
  };
}

}  // namespace rsz
