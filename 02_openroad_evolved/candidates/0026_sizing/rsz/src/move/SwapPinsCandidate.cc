// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "SwapPinsCandidate.hh"

#include <utility>
#include <vector>

#include "MoveCandidate.hh"
#include "OptimizerTypes.hh"
#include "rsz/Resizer.hh"
#include "sta/Liberty.hh"
#include "sta/Network.hh"
#include "sta/NetworkClass.hh"
#include "utl/Logger.h"

namespace rsz {

using utl::RSZ;

SwapPinsCandidate::SwapPinsCandidate(Resizer& resizer,
                                     const Target& target,
                                     sta::Instance* drvr,
                                     sta::LibertyPort* drvr_port,
                                     sta::LibertyPort* input_port,
                                     sta::LibertyPort* swap_port,
                                     const float current_delay,
                                     const float swap_delay)
    : MoveCandidate(resizer, target),
      drvr_(drvr),
      drvr_port_(drvr_port),
      input_port_(input_port),
      swap_port_(swap_port),
      delay_state_{.current_delay = current_delay, .swap_delay = swap_delay}
{
}

SwapPinsCandidate::SwapPinsCandidate(
    Resizer& resizer,
    const Target& target,
    sta::Instance* drvr,
    sta::LibertyPort* drvr_port,
    std::vector<PortSwap> swaps,
    std::vector<sta::LibertyPort*> class_ports,
    const float score,
    std::vector<PermutationRecord>* record_sink)
    : MoveCandidate(resizer, target),
      drvr_(drvr),
      drvr_port_(drvr_port),
      input_port_(swaps.empty() ? nullptr : swaps.front().first),
      swap_port_(swaps.empty() ? nullptr : swaps.front().second),
      swaps_(std::move(swaps)),
      class_ports_(std::move(class_ports)),
      perm_score_(score),
      record_sink_(record_sink)
{
}

Estimate SwapPinsCandidate::estimate()
{
  if (!swaps_.empty()) {
    return {.legal = perm_score_ > 0.0f, .score = perm_score_};
  }
  const float score = delay_state_.current_delay - delay_state_.swap_delay;
  return {.legal = score > 0.0f, .score = score};
}

MoveResult SwapPinsCandidate::apply()
{
  sta::Network* network = resizer_.network();
  if (!swaps_.empty()) {
    // The generator has verified that no net of the class is dont-touch, so
    // every journaled swapPins below succeeds; a failure still rejects and
    // the caller's journal restores the partial permutation.
    for (const PortSwap& swap : swaps_) {
      debugPrint(resizer_.logger(),
                 RSZ,
                 "swap_pins_move",
                 1,
                 "ACCEPT SwapPinsMove (permutation) {}: Cell {}, pins {} <-> "
                 "{}",
                 network->pathName(drvr_),
                 drvr_port_->libertyCell()->name(),
                 swap.first->name(),
                 swap.second->name());
      if (!resizer_.swapPins(drvr_, swap.first, swap.second)) {
        return rejectedMove();
      }
    }
    if (record_sink_ != nullptr) {
      PermutationRecord record;
      record.inst_name = network->pathName(drvr_);
      for (sta::LibertyPort* port : class_ports_) {
        const sta::Pin* pin = network->findPin(drvr_, port);
        const sta::Net* net = pin != nullptr ? network->net(pin) : nullptr;
        record.port_nets.emplace_back(
            port->name(), net != nullptr ? network->pathName(net) : "");
      }
      record_sink_->push_back(std::move(record));
    }
    return {
        .accepted = true,
        .type = MoveType::kSwapPins,
        .move_count = 1,
        .touched_instances = {drvr_},
    };
  }

  sta::Pin* drvr_pin = network->findPin(drvr_, drvr_port_);
  debugPrint(resizer_.logger(),
             RSZ,
             "swap_pins_move",
             1,
             "ACCEPT SwapPinsMove {}: Cell {}, pins {} <-> {}",
             network->name(drvr_pin),
             drvr_port_->libertyCell()->name(),
             input_port_->name(),
             swap_port_->name());

  if (!resizer_.swapPins(drvr_, input_port_, swap_port_)) {
    return rejectedMove();
  }
  return {
      .accepted = true,
      .type = MoveType::kSwapPins,
      .move_count = 1,
      .touched_instances = {drvr_},
  };
}

}  // namespace rsz
