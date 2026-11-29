// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#pragma once

#include <cstdint>
#include <string>
#include <utility>
#include <vector>

#include "SetupLegacyBase.hh"
#include "sta/Delay.hh"
#include "sta/Graph.hh"
#include "sta/Liberty.hh"

namespace rsz {

// Default single-threaded setup-repair phase.  This preserves the original
// endpoint/path-driver repair loop when the LEGACY phase is selected.
class SetupLegacyPolicy : public SetupLegacyBase
{
 public:
  using SetupLegacyBase::SetupLegacyBase;

  const char* name() const override { return "SetupLegacyPolicy"; }
  void iterate() override;

 protected:
  // Mutable progress counters for the main endpoint repair loop.
  struct MainRepairState
  {
    int end_index{0};
    int max_end_count{0};
    int num_viols{0};
    int opto_iteration{0};
    float initial_tns{0.0f};
    float prev_tns{0.0f};
    float fix_rate_threshold{0.0f};
    bool prev_termination{false};
    bool two_cons_terminations{false};
    char phase_marker{'*'};
  };

  bool initializeMainRepair(MainRepairState& main_state,
                            ViolatingEnds& violating_ends);
  void runMainRepairLoop(const ViolatingEnds& violating_ends,
                         MainRepairState& main_state);
  virtual bool beginEndpointRepair(
      const std::pair<sta::Vertex*, sta::Slack>& end_original_slack,
      MainRepairState& main_state,
      EndpointRepairState& endpoint_state);
  virtual void repairEndpoint(EndpointRepairState& endpoint_state,
                              MainRepairState& main_state);
  virtual const char* phaseName() const { return "LEGACY"; }
  virtual const char* phaseSummaryTitle() const
  {
    return "LEGACY Phase Summary";
  }
  virtual const char* phaseEndpointProfilerTitle() const
  {
    return "LEGACY Phase Endpoint Profiler";
  }
  // Bottleneck-driven TNS recovery run after the unchanged stock loop.  Keeps
  // a trial move only if design WNS stays >= the post-stock WNS and design TNS
  // improves.  Only active for the LEGACY phase.
  void runTnsRecovery();

  // Slack reclamation (iterated local search perturbation): downsizes
  // positive-slack cells that load violating data paths, in journaled batches
  // with bisection rollback, floored at the ratcheted WNS.
  struct ReclaimStats
  {
    int64_t ranked{0};
    int64_t batches{0};
    int64_t rejected{0};
    int64_t applied{0};
    int64_t evals_left{0};
  };
  struct ReclaimCandidate
  {
    std::string load_pin;
    sta::LibertyCell* old_cell{nullptr};
    sta::LibertyCell* new_cell{nullptr};
    double score{0.0};
  };
  void reclaimSlack(sta::Slack& floor_wns,
                    float& cur_tns,
                    ReclaimStats& stats);
  std::vector<ReclaimCandidate> collectReclaimCandidates();
  void tryReclaimGroup(const std::vector<ReclaimCandidate>& cands,
                       size_t lo,
                       size_t hi,
                       sta::Slack& floor_wns,
                       float& cur_tns,
                       ReclaimStats& stats);
  // Critical-sink load shielding: for non-upsizable data-path drivers, buffer
  // the slack-tolerant sinks (best-of-3 buffer strengths, real STA, journaled).
  struct ShieldStats
  {
    int64_t drivers{0};
    int64_t tried{0};
    int64_t rejected_wns{0};
    int64_t rejected_endpoint{0};
    int64_t rejected_tns{0};
    int64_t applied{0};
  };
  void shieldTolerantLoads(sta::Slack& floor_wns,
                           float& cur_tns,
                           ShieldStats& stats);
  // Lagrangian (TILOS-style) sensitivity batch sizing with price-weighted
  // endpoint guards, measured on real STA and journaled per batch.
  struct LrStats
  {
    int64_t ranked{0};
    int64_t batches{0};
    int64_t rejected_wns{0};
    int64_t rejected_guard{0};
    int64_t rejected_price{0};
    int64_t applied{0};
    int64_t evals_left{0};
  };
  void lagrangianSizing(sta::Slack& floor_wns, float& cur_tns, LrStats& stats);
  bool pathImproved(sta::Slack end_slack,
                    sta::Slack worst_slack,
                    sta::Slack prev_end_slack,
                    sta::Slack prev_worst_slack) const;
};

}  // namespace rsz
