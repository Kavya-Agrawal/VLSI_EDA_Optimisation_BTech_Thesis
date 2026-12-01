// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#pragma once

#include <cstdint>
#include <memory>
#include <unordered_map>
#include <vector>

#include "MoveCandidate.hh"
#include "MoveGenerator.hh"
#include "SwapPinsCandidate.hh"
#include "OptimizerTypes.hh"
#include "rsz/Resizer.hh"

namespace sta {
class FuncExpr;
class Instance;
class LibertyCell;
class LibertyPort;
class MinMax;
class Pin;
class Scene;
}  // namespace sta

namespace rsz {

// Finds functionally equivalent input pins and produces SwapPinsCandidates
// that move the critical signal onto a faster Liberty arc.
//
// Equivalence is determined by Boolean simulation of the cell's function
// expression (simulateExpr / equivCellPins).  For each equivalent pair
// the generator evaluates the arc delay under the current load cap and
// input slew; if swapping improves delay, a candidate is produced.
class SwapPinsGenerator : public MoveGenerator
{
 public:
  // === Construction =========================================================
  explicit SwapPinsGenerator(const GeneratorContext& context);
  // Reports the RSZ_EVOLVE permutation counters of this generator's lifetime.
  ~SwapPinsGenerator() override;

  // === MoveGenerator API ====================================================
  MoveType type() const override { return MoveType::kSwapPins; }
  bool isApplicable(const Target& target) const override;
  std::vector<std::unique_ptr<MoveCandidate>> generate(
      const Target& target) override;

 private:
  // === Helper types =========================================================
  using LibertyPortVec = std::vector<sta::LibertyPort*>;
  using EquivPinMap = std::unordered_map<sta::LibertyPort*, LibertyPortVec>;

  // === Driver and candidate selection helpers ==============================
  bool resolveDriverContext(const Target& target,
                            sta::Pin*& drvr_pin,
                            sta::Instance*& drvr,
                            sta::LibertyPort*& drvr_port,
                            const sta::Scene*& scene,
                            const sta::MinMax*& min_max) const;
  std::vector<std::unique_ptr<MoveCandidate>> buildCandidates(
      const Target& target) const;
  bool loadInputPort(const Target& target, sta::LibertyPort*& input_port) const;
  bool selectSwapPort(sta::Instance* drvr,
                      sta::LibertyPort* drvr_port,
                      sta::LibertyPort* input_port,
                      const sta::Scene* scene,
                      const sta::MinMax* min_max,
                      float load_cap,
                      sta::LibertyPort*& swap_port,
                      float& current_delay,
                      float& swap_delay) const;

  // === Multi-output permutation search =====================================
  // Enumerates every assignment of the nets of the equivalence class of
  // input_port to its pins and scores it by the predicted worst slack (then
  // the summed negative slack) over all outputs of the cell, using the
  // measured arrivals/slews of every input and the measured required times
  // of every output.  Returns a candidate when a strictly better assignment
  // than the current one exists.
  std::unique_ptr<MoveCandidate> buildPermutationCandidate(
      const Target& target,
      sta::Instance* drvr,
      sta::LibertyPort* drvr_port,
      sta::LibertyPort* input_port,
      const LibertyPortVec& equiv_ports,
      sta::LibertyPort* stock_swap,
      const sta::Scene* scene,
      const sta::MinMax* min_max,
      bool& model_built) const;
  const LibertyPortVec& equivPorts(const sta::LibertyCell* cell,
                                   sta::LibertyPort* input_port) const;

  // === Functional-equivalence cache ========================================
  mutable EquivPinMap equiv_pin_map_;

  // === RSZ_EVOLVE instrumentation ==========================================
  mutable int64_t perm_cells_evaluated_{0};
  mutable int64_t perm_assignments_scored_{0};
  mutable int64_t perm_candidates_{0};
  mutable int64_t perm_multi_swap_candidates_{0};
  mutable int64_t perm_differs_from_stock_{0};
  mutable int64_t perm_vetoed_stock_swap_{0};
  mutable std::vector<SwapPinsCandidate::PermutationRecord> perm_records_;
};

}  // namespace rsz
