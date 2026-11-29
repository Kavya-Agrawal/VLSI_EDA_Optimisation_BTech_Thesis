// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "SetupLegacyPolicy.hh"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>
#include <memory>
#include <optional>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <utility>

#include "MoveCommitter.hh"
#include "MoveGenerator.hh"
#include "OptimizerTypes.hh"
#include "RepairSetupProfiler.hh"
#include "RepairTargetCollector.hh"
#include "db_sta/dbSta.hh"
#include "est/EstimateParasitics.h"
#include "policy/OptimizationPolicy.hh"
#include "rsz/Resizer.hh"
#include "sta/Delay.hh"
#include "sta/Fuzzy.hh"
#include "sta/Graph.hh"
#include "sta/GraphClass.hh"
#include "sta/Liberty.hh"
#include "sta/MinMax.hh"
#include "sta/Network.hh"
#include "sta/NetworkClass.hh"
#include "sta/Path.hh"
#include "sta/PathExpanded.hh"
#include "sta/PortDirection.hh"
#include "sta/Sta.hh"
#include "utl/Logger.h"
#include "utl/timer.h"

namespace rsz {

using std::pair;
using utl::RSZ;

namespace {
static constexpr int kDelayDigits = 3;

}  // namespace

void SetupLegacyPolicy::iterate()
{
  committer_.tracker().capturePrePhaseSlack();
  buildMainMoveSequence(/*log_sequence=*/false);

  MainRepairState main_state;
  main_state.opto_iteration = setup_context_.iteration;
  main_state.initial_tns = setup_context_.initial_tns;
  main_state.prev_tns = setup_context_.initial_tns;
  main_state.phase_marker = phaseMarkerForIndex(setup_context_.phase_index);

  ViolatingEnds violating_ends;
  if (initializeMainRepair(main_state, violating_ends)) {
    runMainRepairLoop(violating_ends, main_state);
  }

  if (std::strcmp(phaseName(), "LEGACY") == 0) {
    runTnsRecovery();
  }

  committer_.printTrackerPhaseSummary(
      phaseSummaryTitle(), phaseEndpointProfilerTitle(), true);

  // Propagate accumulator deltas back to the sequencer.
  setup_context_.iteration = main_state.opto_iteration;
  setup_context_.violation_count = main_state.num_viols;
  setup_context_.initial_tns = main_state.initial_tns;
  setup_context_.previous_tns = main_state.prev_tns;
  markRunComplete(true);
}

bool SetupLegacyPolicy::initializeMainRepair(MainRepairState& main_state,
                                             ViolatingEnds& violating_ends)
{
  const float setup_slack_margin = config_.setup_slack_margin;
  violating_ends = collectViolatingEndpoints(setup_slack_margin);

  // prepareForPhasePipeline already rejected the zero-violation case, but the
  // collector can re-filter here if slack margin semantics differ.
  if (violating_ends.empty()) {
    RepairSetupProfiler::stop("no_violating_endpoints");
    debugPrint(logger_,
               RSZ,
               "repair_setup",
               1,
               "{}{} Phase: No violating endpoints, exiting",
               phaseName(),
               main_state.phase_marker);
    return false;
  }

  debugPrint(logger_,
             RSZ,
             "repair_setup",
             1,
             "{}{} Phase: {} violating endpoints found",
             phaseName(),
             main_state.phase_marker,
             violating_ends.size());

  main_state.max_end_count = std::max(
      static_cast<int>(violating_ends.size() * config_.repair_tns_end_percent),
      1);
  main_state.initial_tns = totalNegativeSlack();
  main_state.prev_tns = main_state.initial_tns;
  main_state.num_viols = violating_ends.size();
  main_state.fix_rate_threshold = inc_fix_rate_threshold_;

  printProgress(main_state.opto_iteration, false, main_state.phase_marker);

  setup_context_.min_viol = -violating_ends.back().second;
  setup_context_.max_viol = -violating_ends.front().second;
  return true;
}

bool SetupLegacyPolicy::beginEndpointRepair(
    const pair<sta::Vertex*, sta::Slack>& end_original_slack,
    MainRepairState& main_state,
    EndpointRepairState& endpoint_state)
{
  if (!beginJournaledEndpointSearch(end_original_slack,
                                    main_state.max_end_count,
                                    main_state.end_index,
                                    endpoint_state)) {
    return false;
  }

  debugPrint(logger_,
             RSZ,
             "repair_setup",
             1,
             "{}{} Phase: Doing endpoint {} ({}/{}) WNS = {}, "
             "endpoint slack = {}, TNS = {}",
             phaseName(),
             main_state.phase_marker,
             endpoint_state.end->name(network_),
             main_state.end_index,
             main_state.max_end_count,
             delayAsString(endpoint_state.worst_slack, kDelayDigits, sta_),
             delayAsString(endpoint_state.end_slack, kDelayDigits, sta_),
             delayAsString(main_state.prev_tns, 1, sta_));

  endpoint_state.prev_end_slack = endpoint_state.end_slack;
  endpoint_state.prev_worst_slack = endpoint_state.worst_slack;
  return true;
}

void SetupLegacyPolicy::repairEndpoint(EndpointRepairState& endpoint_state,
                                       MainRepairState& main_state)
{
  const float setup_slack_margin = config_.setup_slack_margin;
  while (endpoint_state.pass <= config_.max_passes) {
    const ProfileIteration iteration("legacy_pass");
    ++main_state.opto_iteration;
    if (config_.verbose || main_state.opto_iteration == 1) {
      printProgress(main_state.opto_iteration, false, main_state.phase_marker);
    }

    if (terminateProgress(main_state.opto_iteration,
                          main_state.initial_tns,
                          main_state.prev_tns,
                          main_state.fix_rate_threshold,
                          main_state.end_index,
                          main_state.max_end_count,
                          phaseName(),
                          main_state.phase_marker)) {
      recordTermination(main_state.prev_termination,
                        main_state.two_cons_terminations);
      debugPrint(
          logger_,
          RSZ,
          "repair_setup",
          2,
          "{}{} Phase: Restoring best slack; endpoint slack = {}, "
          "WNS = {}",
          phaseName(),
          main_state.phase_marker,
          delayAsString(endpoint_state.prev_end_slack, kDelayDigits, sta_),
          delayAsString(endpoint_state.prev_worst_slack, kDelayDigits, sta_));
      restoreEndpointState(endpoint_state);
      break;
    }
    if (main_state.opto_iteration % opto_small_interval_ == 0) {
      main_state.prev_termination = false;
    }

    // Exit early once the endpoint is clean or the move sequence stalls.
    if (sta::fuzzyGreaterEqual(endpoint_state.end_slack, setup_slack_margin)) {
      RepairSetupProfiler::stop("endpoint_repaired");
      --main_state.num_viols;
      debugPrint(logger_,
                 RSZ,
                 "repair_setup",
                 1,
                 "{}{} Phase: Endpoint slack {} meets slack margin {}, "
                 "done",
                 phaseName(),
                 main_state.phase_marker,
                 delayAsString(endpoint_state.worst_slack, kDelayDigits, sta_),
                 delayAsString(setup_slack_margin, kDelayDigits, sta_));
      finishEndpointSearch(endpoint_state);
      break;
    }

    const bool log_change_summary = logger_->debugCheck(RSZ, "repair_setup", 3);
    float prev_tns_local = 0.0;
    if (log_change_summary) {
      prev_tns_local = totalNegativeSlack();
    }

    sta::Path* end_path = endpointWorstPath(endpoint_state.end);
    const bool changed = repairPath(
        end_path, endpoint_state.end_slack, endpoint_state.force_single_repair);
    if (!changed) {
      RepairSetupProfiler::stop("no_change");
      if (endpoint_state.pass != 1) {
        debugPrint(logger_,
                   RSZ,
                   "repair_setup",
                   2,
                   "{}{} Phase: No change after {} decreasing slack "
                   "passes.",
                   phaseName(),
                   main_state.phase_marker,
                   endpoint_state.decreasing_slack_passes);
        debugPrint(
            logger_,
            RSZ,
            "repair_setup",
            2,
            "{}{} Phase: Restoring best slack; endpoint slack = "
            "{}, WNS = {}",
            phaseName(),
            main_state.phase_marker,
            delayAsString(endpoint_state.prev_end_slack, kDelayDigits, sta_),
            delayAsString(endpoint_state.prev_worst_slack, kDelayDigits, sta_));
      }
      debugPrint(logger_,
                 RSZ,
                 "repair_setup",
                 1,
                 "{}{} Phase: No change possible for endpoint {} ",
                 phaseName(),
                 main_state.phase_marker,
                 endpoint_state.end->name(network_));
      finishEndpointSearch(endpoint_state);
      break;
    }

    resizer_.updateParasiticsAndTiming();
    refreshEndpointSlacks(endpoint_state);

    // Promote only the passes that improve the tracked objective.
    const bool better = pathImproved(endpoint_state.end_slack,
                                     endpoint_state.worst_slack,
                                     endpoint_state.prev_end_slack,
                                     endpoint_state.prev_worst_slack);

    float new_tns = 0.0f;

    // The profiler records the per-pass WNS/TNS trajectory even when the
    // debug summary does not need the TNS query.
    if (log_change_summary || RepairSetupProfiler::enabled()) {
      new_tns = totalNegativeSlack();
      RepairSetupProfiler::qor(
          "pass_after", endpoint_state.worst_slack, new_tns);
    }
    if (log_change_summary) {
      const ProfileScope profile("reporting");
      debugPrint(
          logger_,
          RSZ,
          "repair_setup",
          3,
          "{}{} Phase: {} after changes: WNS ({} -> {}) TNS "
          "({} -> {}) Endpoint slack ({} -> {})",
          phaseName(),
          main_state.phase_marker,
          better ? "Improved" : "Worsened",
          delayAsString(endpoint_state.prev_worst_slack, kDelayDigits, sta_),
          delayAsString(endpoint_state.worst_slack, kDelayDigits, sta_),
          delayAsString(prev_tns_local, 1, sta_),
          delayAsString(new_tns, 1, sta_),
          delayAsString(endpoint_state.prev_end_slack, kDelayDigits, sta_),
          delayAsString(endpoint_state.end_slack, kDelayDigits, sta_));
    }

    if (better) {
      if (sta::fuzzyGreaterEqual(endpoint_state.end_slack,
                                 setup_slack_margin)) {
        --main_state.num_viols;
      }
      endpoint_state.prev_end_slack = endpoint_state.end_slack;
      endpoint_state.prev_worst_slack = endpoint_state.worst_slack;
      endpoint_state.decreasing_slack_passes = 0;
      endpoint_state.force_single_repair = false;
      saveImprovedCheckpoint(endpoint_state);
    } else {
      RepairSetupProfiler::event("checkpoint_misses");
      endpoint_state.force_single_repair = true;
      ++endpoint_state.decreasing_slack_passes;
      if (endpoint_state.decreasing_slack_passes
          > decreasing_slack_max_passes_) {
        RepairSetupProfiler::stop("max_decreasing_slack_passes");
        debugPrint(logger_,
                   RSZ,
                   "repair_setup",
                   2,
                   "{}{} Phase: Endpoint {} stuck after {} "
                   "non-improving passes (limit {})",
                   phaseName(),
                   main_state.phase_marker,
                   network_->pathName(endpoint_state.end->pin()),
                   endpoint_state.decreasing_slack_passes,
                   decreasing_slack_max_passes_);
        debugPrint(
            logger_,
            RSZ,
            "repair_setup",
            2,
            "{}{} Phase: Restoring best slack; endpoint slack = "
            "{}, WNS = {}",
            phaseName(),
            main_state.phase_marker,
            delayAsString(endpoint_state.prev_end_slack, kDelayDigits, sta_),
            delayAsString(endpoint_state.prev_worst_slack, kDelayDigits, sta_));
        restoreEndpointState(endpoint_state);
        break;
      }
      debugPrint(logger_,
                 RSZ,
                 "repair_setup",
                 3,
                 "{}{} Phase: Allowing decreasing slack for {}/{} passes",
                 phaseName(),
                 main_state.phase_marker,
                 endpoint_state.decreasing_slack_passes,
                 decreasing_slack_max_passes_);
    }

    // Global guards stop searching and let post-loop cleanup finalize the
    // endpoint journal.
    if (resizer_.overMaxArea()) {
      RepairSetupProfiler::stop("max_area");
      debugPrint(logger_,
                 RSZ,
                 "repair_setup",
                 1,
                 "{}{} Phase: Over max area, exiting",
                 phaseName(),
                 main_state.phase_marker);
      break;
    }
    if (main_state.end_index == 1 && endpoint_state.worst_vertex != nullptr
        && endpoint_state.end != endpoint_state.worst_vertex) {
      endpoint_state.end = endpoint_state.worst_vertex;
      endpoint_state.end_slack = endpoint_state.worst_slack;
      target_collector_->useWorstEndpoint(endpoint_state.end);
      committer_.setCurrentEndpoint(endpoint_state.end->pin());
    }

    ++endpoint_state.pass;
    if (config_.max_iterations > 0
        && main_state.opto_iteration >= config_.max_iterations) {
      RepairSetupProfiler::stop("max_iterations");
      break;
    }

    if (endpoint_state.pass > config_.max_passes) {
      RepairSetupProfiler::stop("max_passes");
    }
  }

  if (endpoint_state.journal_open) {
    if (endpoint_state.decreasing_slack_passes > 0) {
      debugPrint(
          logger_,
          RSZ,
          "repair_setup",
          2,
          "{}{} Phase: Restoring best slack; endpoint slack = {}, "
          "WNS = {}",
          phaseName(),
          main_state.phase_marker,
          delayAsString(endpoint_state.prev_end_slack, kDelayDigits, sta_),
          delayAsString(endpoint_state.prev_worst_slack, kDelayDigits, sta_));
      restoreEndpointState(endpoint_state);
    } else {
      acceptEndpointState(endpoint_state);
    }
  }
}

void SetupLegacyPolicy::runMainRepairLoop(const ViolatingEnds& violating_ends,
                                          MainRepairState& main_state)
{
  const utl::DebugScopedTimer timer(
      logger_,
      RSZ,
      "repair_setup",
      10,
      fmt::format(
          "{}{} Phase Time: {{}}", phaseName(), main_state.phase_marker));
  for (const pair<sta::Vertex*, sta::Slack>& end_original_slack :
       violating_ends) {
    // Stop before starting a new endpoint after reaching the global limit.
    if (reachedIterationLimit(main_state.opto_iteration,
                              config_.max_iterations)) {
      RepairSetupProfiler::stop("max_iterations");
      break;
    }

    EndpointRepairState endpoint_state;
    if (!beginEndpointRepair(end_original_slack, main_state, endpoint_state)) {
      break;
    }

    repairEndpoint(endpoint_state, main_state);

    if (config_.verbose || main_state.opto_iteration == 1) {
      printProgress(main_state.opto_iteration, true, main_state.phase_marker);
    }
    if (main_state.two_cons_terminations) {
      RepairSetupProfiler::stop("consecutive_terminations");
      debugPrint(logger_,
                 RSZ,
                 "repair_setup",
                 1,
                 "{}{} Phase: Exiting due to no TNS progress for two "
                 "opto cycles",
                 phaseName(),
                 main_state.phase_marker);
      break;
    }
  }

  printProgress(main_state.opto_iteration, true, main_state.phase_marker);
  reportPhaseComplete(phaseName(), main_state.phase_marker);
}

void SetupLegacyPolicy::runTnsRecovery()
{
  constexpr int kTopPaths = 400;
  constexpr int kTopDrivers = 50;
  constexpr int kMaxRounds = 5;
  constexpr int kAttemptsPerDriver = 3;
  constexpr float kMinTnsGain = 0.5e-12f;

  int64_t trials = 0;
  int64_t kept = 0;
  int64_t rounds = 0;
  int64_t rejected_wns = 0;
  int64_t rejected_tns = 0;
  int64_t drivers_ranked = 0;

  const MoveType all_types[] = {MoveType::kSizeUp,
                                MoveType::kSizeUpMatch,
                                MoveType::kSizeDownFanout,
                                MoveType::kBuffer,
                                MoveType::kClone,
                                MoveType::kSwapPins,
                                MoveType::kVtSwap,
                                MoveType::kUnbuffer,
                                MoveType::kSplitLoad,
                                MoveType::kReroute};
  int stock_moves = 0;
  for (const MoveType type : all_types) {
    stock_moves += committedMoves(type);
  }
  const int move_cap = std::max(30, stock_moves / 10);
  int move_cap_dyn = move_cap;
  constexpr int kReclaimCycles = 2;

  sta::Slack wns_floor = 0.0;
  sta::Vertex* wns_vertex = nullptr;
  target_collector_->worstSlack(wns_floor, wns_vertex);
  const float setup_slack_margin = config_.setup_slack_margin;

  float cur_tns = totalNegativeSlack();
  const sta::Slack champion_wns = wns_floor;
  auto run_greedy = [&](const sta::Slack floor_wns) {
    for (int round = 0; round < kMaxRounds && kept < move_cap_dyn; ++round) {
      if (resizer_.overMaxArea()) {
        break;
      }
      ++rounds;
      const ViolatingEnds ends = collectViolatingEndpoints(setup_slack_margin);
      if (ends.empty()) {
        break;
      }

      // Rank drivers by slack-weighted count of violating paths through them.
      struct Bottleneck
      {
        std::string name;
        double weight{0.0};
      };
      std::vector<Bottleneck> bottlenecks;
      std::unordered_map<const sta::Pin*, size_t> index_of;
      const int path_count
          = std::min(static_cast<int>(ends.size()), kTopPaths);
      for (int i = 0; i < path_count; ++i) {
        sta::Path* path = endpointWorstPath(ends[i].first);
        if (path == nullptr) {
          continue;
        }
        sta::PathExpanded expanded(path, sta_);
        const double weight = -static_cast<double>(ends[i].second);
        for (size_t k = expanded.startIndex(); k < expanded.size(); ++k) {
          const sta::Path* p = expanded.path(k);
          sta::Vertex* v = p->vertex(sta_);
          const sta::Pin* pin = p->pin(sta_);
          if (!v->isDriver(network_) || network_->isTopLevelPort(pin)) {
            continue;
          }
          auto [it, inserted] = index_of.emplace(pin, bottlenecks.size());
          if (inserted) {
            bottlenecks.push_back({network_->pathName(pin), 0.0});
          }
          bottlenecks[it->second].weight += weight;
        }
      }
      std::ranges::stable_sort(
          bottlenecks, [](const Bottleneck& a, const Bottleneck& b) {
            if (a.weight != b.weight) {
              return a.weight > b.weight;
            }
            return a.name < b.name;
          });
      drivers_ranked += static_cast<int64_t>(bottlenecks.size());

      int round_kept = 0;
      const int driver_count
          = std::min(static_cast<int>(bottlenecks.size()), kTopDrivers);
      for (int d = 0; d < driver_count && kept < move_cap_dyn; ++d) {
        std::unordered_set<MoveType> rejected_types;
        for (int attempt = 0; attempt < kAttemptsPerDriver; ++attempt) {
          // Resolve by name: earlier trials may have replaced objects.
          const sta::Pin* pin = network_->findPin(bottlenecks[d].name.c_str());
          if (pin == nullptr) {
            break;
          }
          Target target;
          if (!makePinTarget(pin, floor_wns, target)) {
            break;
          }
          committer_.beginJournal();
          int changed = 0;
          std::optional<MoveType> accepted_type;
          ++trials;
          const bool moved = tryRepairTarget(
              target, 1, changed, &rejected_types, accepted_type);
          if (!moved) {
            committer_.restoreJournal();
            break;
          }
          resizer_.updateParasiticsAndTiming();
          sta::Slack wns = 0.0;
          sta::Vertex* wv = nullptr;
          target_collector_->worstSlack(wns, wv);
          const float tns = totalNegativeSlack();
          const bool wns_ok = sta::fuzzyGreaterEqual(wns, floor_wns);
          if (wns_ok && tns >= cur_tns + kMinTnsGain) {
            committer_.commitJournal();
            cur_tns = tns;
            ++kept;
            ++round_kept;
            break;
          }
          if (!wns_ok) {
            ++rejected_wns;
          } else {
            ++rejected_tns;
          }
          committer_.restoreJournal();
          resizer_.updateParasiticsAndTiming();
          if (accepted_type) {
            rejected_types.insert(*accepted_type);
          } else {
            break;
          }
        }
      }
      if (round_kept == 0) {
        break;
      }
    }
  };

  int64_t kept_first_pass = 0;
  int64_t reclaim_cycles = 0;
  ReclaimStats reclaim;
  ReclaimStats sens;
  int64_t sens_rounds = 0;
  if (wns_vertex != nullptr && wns_floor < setup_slack_margin) {
    run_greedy(champion_wns);
    kept_first_pass = kept;
    sta::Slack floor_wns = champion_wns;
    for (int cycle = 0; cycle < kReclaimCycles; ++cycle) {
      if (resizer_.overMaxArea()) {
        break;
      }
      ++reclaim_cycles;
      const int64_t before = reclaim.applied;
      reclaimSlack(floor_wns, cur_tns, reclaim);
      if (reclaim.applied == before) {
        break;
      }
      // Re-run the unchanged greedy on the lightened loads, anchored at the
      // ratcheted WNS floor.
      move_cap_dyn = static_cast<int>(kept) + move_cap;
      run_greedy(floor_wns);
      sta::Slack wns_now = 0.0;
      sta::Vertex* wv_now = nullptr;
      target_collector_->worstSlack(wns_now, wv_now);
      floor_wns = std::max(floor_wns, wns_now);
      cur_tns = totalNegativeSlack();
    }
    // Global sensitivity sizing phase.
    for (int round = 0; round < 3 && !resizer_.overMaxArea(); ++round) {
      const int64_t before = sens.applied;
      ++sens_rounds;
      sensitivitySizing(floor_wns, cur_tns, sens);
      if (sens.applied == before) {
        break;
      }
    }
  }

  logger_->report("RSZ_EVOLVE bottleneck_kept_first_pass fired={}",
                  kept_first_pass);
  logger_->report("RSZ_EVOLVE sens_rounds fired={}", sens_rounds);
  logger_->report("RSZ_EVOLVE sens_cells_ranked fired={}", sens.ranked);
  logger_->report("RSZ_EVOLVE sens_batches_tried fired={}", sens.batches);
  logger_->report("RSZ_EVOLVE sens_batches_rejected fired={}", sens.rejected);
  logger_->report("RSZ_EVOLVE sens_committed_applied fired={}", sens.applied);
  logger_->report("RSZ_EVOLVE reclaim_cycles fired={}", reclaim_cycles);
  logger_->report("RSZ_EVOLVE reclaim_cells_ranked fired={}", reclaim.ranked);
  logger_->report("RSZ_EVOLVE reclaim_batches_tried fired={}", reclaim.batches);
  logger_->report("RSZ_EVOLVE reclaim_batches_rejected fired={}",
                  reclaim.rejected);
  logger_->report("RSZ_EVOLVE reclaim_cells_committed_applied fired={}",
                  reclaim.applied);
  logger_->report("RSZ_EVOLVE bottleneck_rounds fired={}", rounds);
  logger_->report("RSZ_EVOLVE bottleneck_drivers_ranked fired={}",
                  drivers_ranked);
  logger_->report("RSZ_EVOLVE bottleneck_trials fired={}", trials);
  logger_->report("RSZ_EVOLVE bottleneck_kept fired={}", kept);
  logger_->report("RSZ_EVOLVE bottleneck_rejected_wns fired={}", rejected_wns);
  logger_->report("RSZ_EVOLVE bottleneck_rejected_tns fired={}", rejected_tns);
}

// Rank positive-slack cells whose input pins load violating data-path nets.
// Score = (path-slack weight of the loaded driver) * (driver resistance) *
// (input-cap reduction of the next smaller equivalent cell), i.e. the predicted
// driver-delay reduction times the violating slack it serves.
std::vector<SetupLegacyPolicy::ReclaimCandidate>
SetupLegacyPolicy::collectReclaimCandidates()
{
  constexpr int kTopPaths = 600;
  constexpr size_t kMaxCandidates = 1024;
  constexpr double kSlackPenaltyRatio = 2.0;
  constexpr double kSlewPenaltyRatio = 2.2;
  constexpr double kSlewLimitFraction = 0.2;

  std::vector<ReclaimCandidate> result;
  const ViolatingEnds ends = collectViolatingEndpoints(config_.setup_slack_margin);
  const int path_count = std::min(static_cast<int>(ends.size()), kTopPaths);

  std::unordered_set<const sta::Pin*> path_pins;
  std::vector<std::pair<const sta::Pin*, double>> drivers;
  std::unordered_map<const sta::Pin*, size_t> driver_index;
  for (int i = 0; i < path_count; ++i) {
    sta::Path* path = endpointWorstPath(ends[i].first);
    if (path == nullptr) {
      continue;
    }
    sta::PathExpanded expanded(path, sta_);
    const double weight = -static_cast<double>(ends[i].second);
    for (size_t k = expanded.startIndex(); k < expanded.size(); ++k) {
      const sta::Pin* pin = expanded.path(k)->pin(sta_);
      path_pins.insert(pin);
      sta::Vertex* v = expanded.path(k)->vertex(sta_);
      if (!v->isDriver(network_) || network_->isTopLevelPort(pin)) {
        continue;
      }
      auto [it, inserted] = driver_index.emplace(pin, drivers.size());
      if (inserted) {
        drivers.emplace_back(pin, 0.0);
      }
      drivers[it->second].second += weight;
    }
  }

  std::unordered_map<const sta::Pin*, size_t> load_index;
  std::vector<std::pair<const sta::Pin*, double>> loads;
  for (const auto& [drvr, weight] : drivers) {
    const sta::Net* net = network_->net(drvr);
    if (net == nullptr || resizer_.dontTouch(net)) {
      continue;
    }
    const sta::LibertyPort* drvr_port = network_->libertyPort(drvr);
    const double r_drvr
        = drvr_port != nullptr ? drvr_port->driveResistance() : 0.0;
    std::unique_ptr<sta::NetConnectedPinIterator> pins(
        network_->connectedPinIterator(net));
    while (pins->hasNext()) {
      const sta::Pin* load = pins->next();
      if (load == drvr || network_->isTopLevelPort(load)
          || !network_->direction(load)->isInput() || path_pins.contains(load)) {
        continue;
      }
      auto [it, inserted] = load_index.emplace(load, loads.size());
      if (inserted) {
        loads.emplace_back(load, 0.0);
      }
      loads[it->second].second += weight * (1.0 + r_drvr * 1e-3);
    }
  }

  const sta::MinMax* max_mm = resizer_.maxAnalysisMode();
  for (const auto& [load, weight] : loads) {
    sta::Instance* inst = network_->instance(load);
    if (inst == nullptr || resizer_.dontTouch(inst) || resizer_.isFixed(inst)
        || !resizer_.isLogicStdCell(inst)) {
      continue;
    }
    sta::LibertyCell* cell = network_->libertyCell(inst);
    const sta::LibertyPort* load_port = network_->libertyPort(load);
    if (cell == nullptr || load_port == nullptr) {
      continue;
    }

    // Slack of the cell: worst over its connected output pins.
    double slack = std::numeric_limits<double>::infinity();
    const sta::Pin* out_pin = nullptr;
    std::unique_ptr<sta::InstancePinIterator> pin_iter(
        network_->pinIterator(inst));
    while (pin_iter->hasNext()) {
      const sta::Pin* p = pin_iter->next();
      if (!network_->direction(p)->isAnyOutput() || network_->net(p) == nullptr) {
        continue;
      }
      sta::Vertex* v = resizer_.graph()->pinDrvrVertex(p);
      if (v == nullptr) {
        continue;
      }
      const double s = sta::delayAsFloat(sta_->slack(v, max_mm));
      if (s < slack) {
        slack = s;
        out_pin = p;
      }
    }
    if (out_pin == nullptr || !(slack > 0.0) || !std::isfinite(slack)) {
      continue;
    }
    const sta::LibertyPort* out_port = network_->libertyPort(out_pin);
    if (out_port == nullptr) {
      continue;
    }

    // Output load seen by this cell (pin caps only).
    double c_out = 0.0;
    {
      std::unique_ptr<sta::NetConnectedPinIterator> opins(
          network_->connectedPinIterator(network_->net(out_pin)));
      while (opins->hasNext()) {
        const sta::LibertyPort* lp = network_->libertyPort(opins->next());
        if (lp != nullptr && lp->direction()->isInput()) {
          c_out += lp->capacitance();
        }
      }
    }

    // Next smaller input-cap equivalent cell.
    const float cap_cur = load_port->capacitance();
    sta::LibertyCell* best = nullptr;
    float best_cap = 0.0f;
    for (sta::LibertyCell* alt : resizer_.getSwappableCells(cell)) {
      if (alt == cell) {
        continue;
      }
      const sta::LibertyPort* ap = alt->findLibertyPort(load_port->name());
      if (ap == nullptr) {
        continue;
      }
      const float cap = ap->capacitance();
      if (cap < cap_cur * 0.999f
          && (best == nullptr || cap > best_cap
              || (cap == best_cap && alt->name() < best->name()))) {
        best = alt;
        best_cap = cap;
      }
    }
    if (best == nullptr) {
      continue;
    }
    const sta::LibertyPort* new_out = best->findLibertyPort(out_port->name());
    if (new_out == nullptr) {
      continue;
    }
    const double d_r
        = std::max(0.0,
                   static_cast<double>(new_out->driveResistance()
                                       - out_port->driveResistance()));
    const double penalty = d_r * c_out;
    if (!(slack > kSlackPenaltyRatio * penalty)) {
      continue;
    }
    float slew_limit = 0.0f;
    bool has_limit = false;
    new_out->slewLimit(max_mm, slew_limit, has_limit);
    if (has_limit && kSlewPenaltyRatio * penalty > kSlewLimitFraction * slew_limit) {
      continue;
    }

    ReclaimCandidate cand;
    cand.load_pin = network_->pathName(load);
    cand.old_cell = cell;
    cand.new_cell = best;
    cand.score = weight * static_cast<double>(cap_cur - best_cap);
    result.push_back(std::move(cand));
  }

  std::ranges::stable_sort(result,
                           [](const ReclaimCandidate& a, const ReclaimCandidate& b) {
                             if (a.score != b.score) {
                               return a.score > b.score;
                             }
                             return a.load_pin < b.load_pin;
                           });
  if (result.size() > kMaxCandidates) {
    result.resize(kMaxCandidates);
  }
  return result;
}

void SetupLegacyPolicy::tryReclaimGroup(
    const std::vector<ReclaimCandidate>& cands,
    const size_t lo,
    const size_t hi,
    sta::Slack& floor_wns,
    float& cur_tns,
    ReclaimStats& stats)
{
  constexpr float kMinTnsGain = 0.5e-12f;
  if (lo >= hi || stats.evals_left <= 0) {
    return;
  }
  --stats.evals_left;
  ++stats.batches;

  committer_.beginJournal();
  int64_t swapped = 0;
  for (size_t i = lo; i < hi; ++i) {
    const sta::Pin* pin = network_->findPin(cands[i].load_pin.c_str());
    if (pin == nullptr) {
      continue;
    }
    sta::Instance* inst = network_->instance(pin);
    if (inst == nullptr || network_->libertyCell(inst) != cands[i].old_cell) {
      continue;
    }
    if (resizer_.replaceCell(inst, cands[i].new_cell, true)) {
      ++swapped;
    }
  }
  if (swapped == 0) {
    committer_.restoreJournal();
    return;
  }

  resizer_.updateParasiticsAndTiming();
  sta::Slack wns = 0.0;
  sta::Vertex* wv = nullptr;
  target_collector_->worstSlack(wns, wv);
  const float tns = totalNegativeSlack();
  if (sta::fuzzyGreaterEqual(wns, floor_wns) && tns >= cur_tns + kMinTnsGain) {
    committer_.commitJournal();
    floor_wns = std::max(floor_wns, wns);
    cur_tns = tns;
    stats.applied += swapped;
    return;
  }

  ++stats.rejected;
  committer_.restoreJournal();
  resizer_.updateParasiticsAndTiming();
  if (hi - lo > 1) {
    const size_t mid = lo + (hi - lo) / 2;
    tryReclaimGroup(cands, lo, mid, floor_wns, cur_tns, stats);
    tryReclaimGroup(cands, mid, hi, floor_wns, cur_tns, stats);
  }
}

void SetupLegacyPolicy::reclaimSlack(sta::Slack& floor_wns,
                                     float& cur_tns,
                                     ReclaimStats& stats)
{
  constexpr size_t kBatch = 16;
  constexpr int64_t kEvalBudget = 160;
  const std::vector<ReclaimCandidate> cands = collectReclaimCandidates();
  stats.ranked += static_cast<int64_t>(cands.size());
  stats.evals_left = kEvalBudget;
  for (size_t lo = 0; lo < cands.size() && stats.evals_left > 0;
       lo += kBatch) {
    if (resizer_.overMaxArea()) {
      break;
    }
    tryReclaimGroup(
        cands, lo, std::min(lo + kBatch, cands.size()), floor_wns, cur_tns, stats);
  }
}

// TILOS-style sensitivity candidates. Each data-path driver on a violating path
// (weighted by its endpoints' share of TNS) is scored for every stronger
// equivalent master by weighted (own delay gain + downstream slew gain -
// upstream cap penalty) per unit area. Ranked cells are packed into batches of
// mutually non-adjacent instances (no shared nets).
std::vector<SetupLegacyPolicy::ReclaimCandidate>
SetupLegacyPolicy::collectSensitivityCandidates()
{
  constexpr int kTopPaths = 400;
  constexpr size_t kBatch = 8;
  constexpr size_t kMaxCandidates = 512;
  constexpr double kSlewToDelay = 0.5;

  struct Driver
  {
    const sta::Pin* pin{nullptr};
    const sta::Pin* in_pin{nullptr};
    const sta::Pin* prev_drvr{nullptr};
    double weight{0.0};
  };
  struct Raw
  {
    ReclaimCandidate cand;
    const sta::Net* net_out{nullptr};
    const sta::Net* net_in{nullptr};
  };
  const sta::MinMax* max_mm = resizer_.maxAnalysisMode();

  const ViolatingEnds ends
      = collectViolatingEndpoints(config_.setup_slack_margin);
  const int path_count = std::min(static_cast<int>(ends.size()), kTopPaths);
  std::vector<Driver> drivers;
  std::unordered_map<const sta::Pin*, size_t> index_of;
  for (int i = 0; i < path_count; ++i) {
    sta::Path* path = endpointWorstPath(ends[i].first);
    if (path == nullptr) {
      continue;
    }
    sta::PathExpanded expanded(path, sta_);
    const double weight = -static_cast<double>(ends[i].second);
    const sta::Pin* last_drvr = nullptr;
    for (size_t k = expanded.startIndex(); k < expanded.size(); ++k) {
      const sta::Path* p = expanded.path(k);
      const sta::Pin* pin = p->pin(sta_);
      if (!p->vertex(sta_)->isDriver(network_)) {
        continue;
      }
      if (network_->isTopLevelPort(pin)) {
        last_drvr = pin;
        continue;
      }
      auto [it, inserted] = index_of.emplace(pin, drivers.size());
      if (inserted) {
        Driver d;
        d.pin = pin;
        d.prev_drvr = last_drvr;
        if (k > expanded.startIndex()) {
          const sta::Pin* ip = expanded.path(k - 1)->pin(sta_);
          if (network_->instance(ip) == network_->instance(pin)) {
            d.in_pin = ip;
          }
        }
        drivers.push_back(d);
      }
      drivers[it->second].weight += weight;
      last_drvr = pin;
    }
  }

  auto pin_cap_sum = [&](const sta::Net* net) {
    double c = 0.0;
    if (net == nullptr) {
      return c;
    }
    std::unique_ptr<sta::NetConnectedPinIterator> it(
        network_->connectedPinIterator(net));
    while (it->hasNext()) {
      const sta::LibertyPort* lp = network_->libertyPort(it->next());
      if (lp != nullptr && lp->direction()->isInput()) {
        c += lp->capacitance();
      }
    }
    return c;
  };

  std::vector<Raw> raws;
  for (const Driver& d : drivers) {
    sta::Instance* inst = network_->instance(d.pin);
    const sta::Net* net = network_->net(d.pin);
    if (inst == nullptr || net == nullptr || resizer_.dontTouch(inst)
        || resizer_.dontTouch(net) || resizer_.isFixed(inst)
        || !resizer_.isLogicStdCell(inst)) {
      continue;
    }
    sta::LibertyCell* cell = network_->libertyCell(inst);
    const sta::LibertyPort* out_port = network_->libertyPort(d.pin);
    if (cell == nullptr || out_port == nullptr) {
      continue;
    }
    const sta::LibertyPort* in_port
        = d.in_pin != nullptr ? network_->libertyPort(d.in_pin) : nullptr;
    const double c_out = pin_cap_sum(net);
    const sta::LibertyPort* prev_port
        = d.prev_drvr != nullptr ? network_->libertyPort(d.prev_drvr) : nullptr;
    const double r_prev
        = prev_port != nullptr ? prev_port->driveResistance() : 0.0;
    const sta::Net* net_in
        = d.in_pin != nullptr ? network_->net(d.in_pin) : nullptr;
    const double c_in_net = pin_cap_sum(net_in);
    double prev_cap_limit = 0.0;
    bool prev_has_limit = false;
    if (prev_port != nullptr) {
      float lim = 0.0f;
      prev_port->capacitanceLimit(max_mm, lim, prev_has_limit);
      prev_cap_limit = lim;
    }

    const double r_old = out_port->driveResistance();
    const double cin_old = in_port != nullptr ? in_port->capacitance() : 0.0;
    sta::LibertyCell* best = nullptr;
    double best_score = 0.0;
    for (sta::LibertyCell* alt : resizer_.getSwappableCells(cell)) {
      if (alt == cell) {
        continue;
      }
      const sta::LibertyPort* new_out = alt->findLibertyPort(out_port->name());
      if (new_out == nullptr) {
        continue;
      }
      const double d_r = r_old - new_out->driveResistance();
      if (!(d_r > 0.0)) {
        continue;
      }
      float cap_lim = 0.0f;
      bool has_cap_lim = false;
      new_out->capacitanceLimit(max_mm, cap_lim, has_cap_lim);
      if (has_cap_lim && c_out > cap_lim) {
        continue;
      }
      double d_cin = 0.0;
      if (in_port != nullptr) {
        const sta::LibertyPort* new_in = alt->findLibertyPort(in_port->name());
        if (new_in == nullptr) {
          continue;
        }
        d_cin = new_in->capacitance() - cin_old;
      }
      if (prev_has_limit && d_cin > 0.0 && c_in_net + d_cin > prev_cap_limit) {
        continue;
      }
      const double gain
          = d_r * c_out * (1.0 + kSlewToDelay) - r_prev * std::max(0.0, d_cin);
      if (!(gain > 0.0)) {
        continue;
      }
      const double d_area
          = std::max(static_cast<double>(alt->area() - cell->area()),
                     0.1 * static_cast<double>(cell->area()));
      const double score = d.weight * gain / d_area;
      if (score > best_score
          || (score == best_score && best != nullptr
              && alt->name() < best->name())) {
        best_score = score;
        best = alt;
      }
    }
    if (best == nullptr) {
      continue;
    }
    Raw r;
    r.cand.load_pin = network_->pathName(d.pin);
    r.cand.old_cell = cell;
    r.cand.new_cell = best;
    r.cand.score = best_score;
    r.net_out = net;
    r.net_in = net_in;
    raws.push_back(std::move(r));
  }

  std::ranges::stable_sort(raws, [](const Raw& a, const Raw& b) {
    if (a.cand.score != b.cand.score) {
      return a.cand.score > b.cand.score;
    }
    return a.cand.load_pin < b.cand.load_pin;
  });
  if (raws.size() > kMaxCandidates) {
    raws.resize(kMaxCandidates);
  }

  std::vector<ReclaimCandidate> result;
  std::vector<bool> used(raws.size(), false);
  size_t group = 0;
  while (result.size() < raws.size()) {
    std::unordered_set<const sta::Net*> nets;
    size_t in_batch = 0;
    for (size_t i = 0; i < raws.size() && in_batch < kBatch; ++i) {
      if (used[i]) {
        continue;
      }
      if (nets.contains(raws[i].net_out)
          || (raws[i].net_in != nullptr && nets.contains(raws[i].net_in))) {
        continue;
      }
      nets.insert(raws[i].net_out);
      if (raws[i].net_in != nullptr) {
        nets.insert(raws[i].net_in);
      }
      used[i] = true;
      raws[i].cand.group = group;
      result.push_back(raws[i].cand);
      ++in_batch;
    }
    ++group;
  }
  return result;
}

void SetupLegacyPolicy::sensitivitySizing(sta::Slack& floor_wns,
                                          float& cur_tns,
                                          ReclaimStats& stats)
{
  constexpr int64_t kEvalBudget = 120;
  const std::vector<ReclaimCandidate> cands = collectSensitivityCandidates();
  stats.ranked += static_cast<int64_t>(cands.size());
  stats.evals_left = kEvalBudget;
  size_t lo = 0;
  while (lo < cands.size() && stats.evals_left > 0) {
    if (resizer_.overMaxArea()) {
      break;
    }
    size_t hi = lo;
    while (hi < cands.size() && cands[hi].group == cands[lo].group) {
      ++hi;
    }
    tryReclaimGroup(cands, lo, hi, floor_wns, cur_tns, stats);
    lo = hi;
  }
}

bool SetupLegacyPolicy::pathImproved(const sta::Slack end_slack,
                                     const sta::Slack worst_slack,
                                     const sta::Slack prev_end_slack,
                                     const sta::Slack prev_worst_slack) const
{
  return sta::fuzzyGreater(worst_slack, prev_worst_slack)
         || (sta::fuzzyEqual(worst_slack, prev_worst_slack)
             && sta::fuzzyGreater(end_slack, prev_end_slack));
}

}  // namespace rsz
