// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#pragma once

#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "MoveCandidate.hh"
#include "OptimizerTypes.hh"
#include "rsz/Resizer.hh"

namespace sta {
class Instance;
class LibertyPort;
class Pin;
}  // namespace sta

namespace rsz {

// Candidate that swaps two functionally equivalent input pins on one gate.
//
// When a cell has symmetric input arcs (determined by Boolean functional
// equivalence), moving the critical-path signal to a faster arc can reduce
// delay without changing the netlist topology.  estimate() compares the
// pre-computed current_delay and swap_delay; apply() rewires the two input
// nets via Resizer::swapPins.
class SwapPinsCandidate : public MoveCandidate
{
 public:
  // A committed multi-pin permutation: the instance and, for every pin of
  // the permuted equivalence class, the net it was connected to right after
  // apply().  Used to verify later that the permutation was kept.
  struct PermutationRecord
  {
    std::string inst_name;
    std::vector<std::pair<std::string, std::string>> port_nets;
  };
  using PortSwap = std::pair<sta::LibertyPort*, sta::LibertyPort*>;

  // === Delay comparison data ===============================================
  // Pre-computed delay pair.  current_delay is the arc delay through the
  // existing input pin; swap_delay is the delay through the alternative
  // symmetric pin.  The score is the positive difference (improvement).
  struct DelayState
  {
    float current_delay{0.0f};
    float swap_delay{0.0f};
  };

  // === Construction =========================================================
  SwapPinsCandidate(Resizer& resizer,
                    const Target& target,
                    sta::Instance* drvr,
                    sta::LibertyPort* drvr_port,
                    sta::LibertyPort* input_port,
                    sta::LibertyPort* swap_port,
                    float current_delay,
                    float swap_delay);
  // Permutation candidate: applies the transpositions in order (each one a
  // journaled Resizer::swapPins).  score is the predicted slack gain (s).
  SwapPinsCandidate(Resizer& resizer,
                    const Target& target,
                    sta::Instance* drvr,
                    sta::LibertyPort* drvr_port,
                    std::vector<PortSwap> swaps,
                    std::vector<sta::LibertyPort*> class_ports,
                    float score,
                    std::vector<PermutationRecord>* record_sink);

  // === MoveCandidate API ====================================================
  Estimate estimate() override;
  MoveResult apply() override;
  MoveType type() const override { return MoveType::kSwapPins; }

 private:
  // === Candidate state ======================================================
  sta::Instance* drvr_{nullptr};
  sta::LibertyPort* drvr_port_{nullptr};
  sta::LibertyPort* input_port_{nullptr};
  sta::LibertyPort* swap_port_{nullptr};
  DelayState delay_state_;
  // Permutation mode (empty swaps_ = stock single swap).
  std::vector<PortSwap> swaps_;
  std::vector<sta::LibertyPort*> class_ports_;
  float perm_score_{0.0f};
  std::vector<PermutationRecord>* record_sink_{nullptr};
};

}  // namespace rsz
