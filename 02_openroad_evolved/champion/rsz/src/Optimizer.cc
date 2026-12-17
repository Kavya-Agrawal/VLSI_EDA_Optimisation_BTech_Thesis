// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "Optimizer.hh"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

#include "GlobalSizingPolicy.hh"
#include "OptimizationPolicy.hh"
#include "OptimizerTypes.hh"
#include "ProgressReporter.hh"
#include "RepairSetupContext.hh"
#include "RepairSetupProfiler.hh"
#include "RepairTargetCollector.hh"
#include "SetupCritVtSwapPolicy.hh"
#include "SetupDirectionalPolicy.hh"
#include "SetupLastGaspPolicy.hh"
#include "SetupLegacyBase.hh"
#include "SetupLegacyPolicy.hh"
#include "SetupParallelEvalPolicy.hh"
#include "SetupReroutePolicy.hh"
#include "SetupTnsPolicy.hh"
#include "SetupWnsPolicy.hh"
#include "db_sta/dbSta.hh"
#include "est/EstimateParasitics.h"
#include "odb/db.h"
#include "rsz/Resizer.hh"
#include "sta/Clock.hh"
#include "sta/Delay.hh"
#include "sta/Fuzzy.hh"
#include "sta/Graph.hh"
#include "sta/MinMax.hh"
#include "sta/Mode.hh"
#include "sta/Sdc.hh"
#include "sta/StringUtil.hh"
#include "utl/Logger.h"
#include "utl/scope.h"

namespace rsz {

Optimizer::Optimizer(Resizer* resizer)
    : resizer_(*resizer), committer_(resizer_)
{
}

Optimizer::~Optimizer() = default;

void Optimizer::configure(const OptimizerRunConfig& config)
{
  config_ = config;
}

namespace {

bool isLegacyCompatiblePhase(const std::string_view phase_name)
{
  return phase_name == "LEGACY" || phase_name == "WNS"
         || phase_name == "WNS_PATH" || phase_name == "WNS_CONE"
         || phase_name == "TNS" || phase_name == "ENDPOINT_FANIN"
         || phase_name == "STARTPOINT_FANOUT" || phase_name == "LAST_GASP";
}

bool containsPhase(const std::vector<std::string>& phase_names,
                   const std::string_view phase_name)
{
  for (const std::string& candidate : phase_names) {
    if (candidate == phase_name) {
      return true;
    }
  }
  return false;
}

std::vector<std::string> appendImplicitCritVtSwapForLegacyPhases(
    const std::vector<std::string>& requested_phase_names)
{
  std::vector<std::string> effective_phase_names = requested_phase_names;
  bool needs_implicit_crit_vt_swap = false;
  for (const std::string& phase_name : requested_phase_names) {
    if (isLegacyCompatiblePhase(phase_name)) {
      needs_implicit_crit_vt_swap = true;
      break;
    }
  }
  if (needs_implicit_crit_vt_swap
      && !containsPhase(effective_phase_names, "CRIT_VT_SWAP")) {
    // Preserve the legacy setup-repair contract: any legacy-compatible phase
    // pipeline gets one post-phase critical VT swap unless the user already
    // requested CRIT_VT_SWAP explicitly.
    effective_phase_names.emplace_back("CRIT_VT_SWAP");
  }
  return effective_phase_names;
}

}  // namespace

std::unique_ptr<OptimizationPolicy> Optimizer::makePolicyForPhase(
    const std::string_view phase_name,
    RepairSetupContext& setup_context)
{
  if (phase_name == "LEGACY") {
    return std::make_unique<SetupLegacyPolicy>(
        resizer_, committer_, setup_context, config_);
  }
  if (phase_name == "WNS" || phase_name == "WNS_PATH") {
    return std::make_unique<SetupWnsPolicy>(
        resizer_, committer_, setup_context, config_, /*use_cone=*/false);
  }
  if (phase_name == "WNS_CONE") {
    return std::make_unique<SetupWnsPolicy>(
        resizer_, committer_, setup_context, config_, /*use_cone=*/true);
  }
  if (phase_name == "TNS") {
    return std::make_unique<SetupTnsPolicy>(
        resizer_, committer_, setup_context, config_);
  }
  if (phase_name == "ENDPOINT_FANIN") {
    return std::make_unique<SetupDirectionalPolicy>(
        resizer_, committer_, setup_context, config_, /*use_starts=*/false);
  }
  if (phase_name == "STARTPOINT_FANOUT") {
    return std::make_unique<SetupDirectionalPolicy>(
        resizer_, committer_, setup_context, config_, /*use_starts=*/true);
  }
  if (phase_name == "LAST_GASP") {
    return std::make_unique<SetupLastGaspPolicy>(
        resizer_, committer_, setup_context, config_);
  }
  if (phase_name == "CRIT_VT_SWAP") {
    return std::make_unique<SetupCritVtSwapPolicy>(
        resizer_, committer_, setup_context, config_);
  }
  if (phase_name == "REROUTE") {
    return std::make_unique<SetupReroutePolicy>(
        resizer_, committer_, setup_context, config_);
  }

  if (phase_name == "PARALLEL_EVAL") {
    return std::make_unique<SetupParallelEvalPolicy>(
        resizer_, committer_, setup_context, config_);
  }
  if (phase_name == "GLOBAL_SIZING") {
    return std::make_unique<GlobalSizingPolicy>(
        resizer_, committer_, setup_context, config_);
  }
  // Only the phases of the README are listed; the experimental PARALLEL_EVAL
  // has a README section.
  resizer_.logger()->error(
      utl::RSZ,
      217,
      "Unknown phase name '{}'. Valid phase names are: LEGACY, WNS, "
      "WNS_PATH, WNS_CONE, TNS, ENDPOINT_FANIN, STARTPOINT_FANOUT, "
      "LAST_GASP, CRIT_VT_SWAP, REROUTE, GLOBAL_SIZING, "
      "PARALLEL_EVAL (experimental)",
      phase_name);
  return nullptr;
}

bool Optimizer::run()
{
  RepairSetupProfiler profile(
      resizer_,
      static_cast<RepairSetupProfiler::Mode>(config_.profile_mode),
      config_.profile_dir);

  const ProfileScope optimizer_scope("optimizer_overhead");
  profile.runConfig(config_);
  // Keep the footprint override local to this optimizer run.
  utl::SetAndRestore<bool> match_cell_footprint_override(
      resizer_.matchCellFootprint(), config_.match_cell_footprint);

  // Common initialize
  {
    const ProfileScope scope("init_onetime");
    resizer_.runRepairSetupPreamble();
    committer_.init();
  }

  // Keep incremental parasitics enabled across the full optimizer run so every
  // policy sees the same ECO invalidation/update behavior.
  est::IncrementalParasiticsGuard parasitics_guard(
      resizer_.estimateParasitics());

  // Get the requested phase string from -phases/-policy/-policies, then
  // restore the legacy implicit critical-VT-swap tail when needed.
  const std::string token_list
      = !config_.phases.empty() ? config_.phases : kDefaultPhases;
  const std::vector<std::string> requested_phase_names
      = sta::parseTokens(token_list);
  const std::vector<std::string> phase_names
      = appendImplicitCritVtSwapForLegacyPhases(requested_phase_names);
  if (phase_names.empty()) {
    resizer_.logger()->error(
        utl::RSZ,
        223,
        "No phase names specified. Valid phase names are: LEGACY, WNS, "
        "WNS_PATH, WNS_CONE, TNS, ENDPOINT_FANIN, STARTPOINT_FANOUT, "
        "LAST_GASP, CRIT_VT_SWAP, REROUTE, GLOBAL_SIZING, "
        "PARALLEL_EVAL (experimental)");
  }

  // Strategy race: the requested pipeline and distinct alternative phase
  // orders all start from one checkpoint; the best measured end state wins.
  struct RaceArm
  {
    std::vector<std::string> phases;
    RaceScore score;
    bool ran{false};
    bool started{false};
  };
  std::vector<RaceArm> arms;
  arms.push_back({phase_names, {}, false, false});
  const bool race_requested = containsPhase(requested_phase_names, "LEGACY")
                              || containsPhase(requested_phase_names,
                                               "PARALLEL_EVAL");
  if (race_requested) {
    const std::vector<std::vector<std::string>> orders
        = {{"PARALLEL_EVAL"},
           {"PARALLEL_EVAL", "LEGACY"},
           {"LEGACY"},
           {"LEGACY", "PARALLEL_EVAL"}};
    constexpr size_t kMaxAlternatives = 3;
    for (const std::vector<std::string>& order : orders) {
      if (arms.size() > kMaxAlternatives) {
        break;
      }
      const std::vector<std::string> effective
          = appendImplicitCritVtSwapForLegacyPhases(order);
      bool duplicate = false;
      for (const RaceArm& arm : arms) {
        duplicate = duplicate || arm.phases == effective;
      }
      if (!duplicate) {
        arms.push_back({effective, {}, false, false});
      }
    }
  }

  int arms_run = 0;
  int alternatives_measured = 0;
  int restores = 0;
  int restore_mismatch = 0;
  int deadline_hits = 0;
  int hold_ineligible = 0;
  int secondary_key_decisions = 0;
  int replay_fallback = 0;
  int winner_index = 0;
  int nonincumbent_won = 0;
  int winner_applied = 0;
  int nonincumbent_moves_applied = 0;
  utl::Logger* logger = resizer_.logger();

  const RaceScore initial = measureRaceScore();
  const bool race = arms.size() > 1 && initial.valid
                    && resizer_.block() != nullptr
                    && initial.wns < config_.setup_slack_margin;
  const float period = raceReferencePeriod();
  const float tie = 1e-3f
                    * (period > 0.0f
                           ? period
                           : std::max(1e-12f, std::abs(initial.wns)));
  // An undo must reproduce the checkpoint before the next arm may start.
  auto restoredExactly = [&](const RaceScore& now) {
    return now.valid == initial.valid && now.drv == initial.drv
           && now.insts == initial.insts
           && std::abs(now.wns - initial.wns) <= 1e-12f
           && std::abs(now.tns - initial.tns)
                  <= 1e-12f + 1e-6f * std::abs(initial.tns);
  };
  auto better = [&](const RaceScore& a, const RaceScore& b, bool& secondary) {
    secondary = false;
    if (a.drv != b.drv) {
      return a.drv < b.drv;
    }
    if (std::abs(a.wns - b.wns) > tie) {
      return a.wns > b.wns;
    }
    secondary = true;
    if (std::abs(a.decile - b.decile) > tie) {
      return a.decile > b.decile;
    }
    return a.tns > b.tns + tie;
  };
  auto eligible = [&](const RaceScore& score, const RaceScore& incumbent) {
    return score.valid && !score.over_area
           && std::min(0.0f, score.hold) + 1e-15f
                  >= std::min(0.0f, incumbent.hold);
  };
  auto reportArm = [&](const char* tag, const size_t index) {
    const RaceScore& s = arms[index].score;
    std::string label;
    for (const std::string& phase : arms[index].phases) {
      label += label.empty() ? phase : " " + phase;
    }
    logger->report(
        "Strategy race {} arm {} [{}]: drv {} wns {:.4e} decile {:.4e} tns "
        "{:.4e} hold {:.4e}",
        tag,
        index,
        label,
        s.drv,
        s.wns,
        s.decile,
        s.tns,
        s.hold);
  };

  std::unique_ptr<RepairSetupContext> setup_context;
  std::vector<std::string> final_phases = phase_names;
  // The last policy picks the layout of the closing progress row when no
  // header was printed.
  bool show_startpoint_metrics = false;
  bool started = true;
  bool race_aborted = false;

  if (race) {
    // Hotfix (operator): no wall-clock watchdog; every arm always runs (bounded by the fixed number of arms),
    // so the winner never depends on machine load.
    // Alternatives first, incumbent last: when the incumbent wins (or the
    // race aborts) its run is kept as is and no replay is needed.
    for (size_t index = 1; index < arms.size(); ++index) {
      committer_.beginRaceCheckpoint();
      RepairSetupContext arm_context(resizer_);
      bool arm_show = false;
      arms[index].started = runPhasePipeline(
          arms[index].phases, arm_context, profile, arm_show);
      arms[index].score = measureRaceScore();
      arms[index].ran = true;
      ++arms_run;
      ++alternatives_measured;
      reportArm("measured", index);
      committer_.restoreRaceCheckpoint();
      ++restores;
      if (!restoredExactly(measureRaceScore())) {
        ++restore_mismatch;
        race_aborted = true;
        break;
      }
    }

    // Incumbent arm, kept in place under the race checkpoint.
    committer_.beginRaceCheckpoint();
    setup_context = std::make_unique<RepairSetupContext>(resizer_);
    started = runPhasePipeline(
        arms[0].phases, *setup_context, profile, show_startpoint_metrics);
    arms[0].score = measureRaceScore();
    arms[0].ran = true;
    arms[0].started = started;
    ++arms_run;
    reportArm("measured", 0);

    size_t winner = 0;
    bool winner_by_secondary = false;
    if (started && !race_aborted) {
      for (size_t index = 1; index < arms.size(); ++index) {
        if (!arms[index].ran || !arms[index].started) {
          continue;
        }
        if (!eligible(arms[index].score, arms[0].score)) {
          ++hold_ineligible;
          continue;
        }
        bool secondary = false;
        if (better(arms[index].score, arms[winner].score, secondary)) {
          winner = index;
          winner_by_secondary = secondary;
        }
      }
    }
    secondary_key_decisions += winner_by_secondary ? 1 : 0;

    if (winner == 0) {
      committer_.commitRaceCheckpoint();
    } else {
      committer_.restoreRaceCheckpoint();
      ++restores;
      const int moves_before = committer_.totalCommittedMoves();
      if (!restoredExactly(measureRaceScore())) {
        ++restore_mismatch;
      }
      // Replay the measured winner from the checkpoint.
      committer_.beginRaceCheckpoint();
      setup_context = std::make_unique<RepairSetupContext>(resizer_);
      bool replay_show = false;
      const bool replay_started = runPhasePipeline(
          arms[winner].phases, *setup_context, profile, replay_show);
      const RaceScore replay = measureRaceScore();
      ++arms_run;
      bool secondary = false;
      if (replay_started && eligible(replay, arms[0].score)
          && !better(arms[0].score, replay, secondary)) {
        committer_.commitRaceCheckpoint();
        show_startpoint_metrics = replay_show;
        final_phases = arms[winner].phases;
        winner_index = static_cast<int>(winner);
        nonincumbent_won = 1;
        winner_applied = 1;
        nonincumbent_moves_applied
            = std::max(0, committer_.totalCommittedMoves() - moves_before);
        logger->report(
            "Strategy race replay arm {}: drv {} wns {:.4e} decile {:.4e} "
            "tns {:.4e}",
            winner,
            replay.drv,
            replay.wns,
            replay.decile,
            replay.tns);
      } else {
        // The replay did not reproduce a result at least as good as the
        // incumbent: fall back to the incumbent pipeline.
        ++replay_fallback;
        committer_.restoreRaceCheckpoint();
        ++restores;
        if (!restoredExactly(measureRaceScore())) {
          ++restore_mismatch;
        }
        setup_context = std::make_unique<RepairSetupContext>(resizer_);
        show_startpoint_metrics = false;
        started = runPhasePipeline(
            arms[0].phases, *setup_context, profile, show_startpoint_metrics);
        ++arms_run;
      }
    }
  } else {
    setup_context = std::make_unique<RepairSetupContext>(resizer_);
    started = runPhasePipeline(
        phase_names, *setup_context, profile, show_startpoint_metrics);
  }

  logger->report("RSZ_EVOLVE race_arms_run fired={}", arms_run);
  logger->report("RSZ_EVOLVE race_alternatives_measured fired={}",
                 alternatives_measured);
  logger->report("RSZ_EVOLVE race_restores fired={}", restores);
  logger->report("RSZ_EVOLVE race_restore_mismatch fired={}",
                 restore_mismatch);
  logger->report("RSZ_EVOLVE race_restore_check_ok fired={}",
                 race && restore_mismatch == 0 ? 1 : 0);
  logger->report("RSZ_EVOLVE race_deadline fired={}", deadline_hits);
  logger->report("RSZ_EVOLVE race_hold_ineligible fired={}", hold_ineligible);
  logger->report("RSZ_EVOLVE race_secondary_key_decisions fired={}",
                 secondary_key_decisions);
  logger->report("RSZ_EVOLVE race_replay_fallback fired={}", replay_fallback);
  logger->report("RSZ_EVOLVE race_winner_index fired={}", winner_index);
  logger->report("RSZ_EVOLVE race_nonincumbent_won fired={}",
                 nonincumbent_won);
  logger->report("RSZ_EVOLVE race_winner_applied fired={}", winner_applied);
  logger->report("RSZ_EVOLVE race_nonincumbent_moves_applied fired={}",
                 nonincumbent_moves_applied);

  if (!started) {
    SetupLegacyPolicy polish(resizer_, committer_, *setup_context, config_);
    polish.runPortfolio(/*enabled=*/false);
    profile.complete(false);
    return false;
  }

  // The implicit VT tail completes before the outer portfolio checkpoint.
  // Nothing later in the pipeline may invalidate the polish acceptance test.
  SetupLegacyPolicy polish(resizer_, committer_, *setup_context, config_);
  polish.runPortfolio(containsPhase(final_phases, "PARALLEL_EVAL")
                      || containsPhase(final_phases, "LEGACY"));

  // Final report
  const ProfileScope report_scope("final_reporting");
  const bool result = reportRunResult(*setup_context, show_startpoint_metrics);
  profile.complete(result);

  return result;
}

bool Optimizer::runPhasePipeline(const std::vector<std::string>& phase_names,
                                 RepairSetupContext& setup_context,
                                 RepairSetupProfiler& profile,
                                 bool& show_startpoint_metrics)
{
  // Phase loop - Run multiple policies sequentially.
  setup_context.phase_pipeline_active = true;
  const int phase_count = phase_names.size();
  for (int i = 0; i < phase_count; ++i) {
    const std::string& phase_name = phase_names[i];
    profile.beginPhase(phase_name, i + 1);
    setup_context.phase_index = i;
    std::unique_ptr<OptimizationPolicy> policy
        = makePolicyForPhase(phase_name, setup_context);

    {
      const ProfileScope scope("init_onetime");
      if (!policy->start()) {
        return false;
      }
    }
    while (!policy->converged()) {
      policy->iterate();
    }
    policy->finish();
    show_startpoint_metrics = policy->showStartpointMetrics();
  }
  return true;
}

Optimizer::RaceScore Optimizer::measureRaceScore() const
{
  RaceScore score;
  sta::dbSta* sta = resizer_.sta();
  const sta::MinMax* max = resizer_.maxAnalysisMode();
  resizer_.updateParasiticsAndTiming();
  sta->findRequireds();
  score.drv = sta->maxSlewViolationCount() + sta->maxCapacitanceViolationCount()
              + sta->fanoutViolationCount(max, sta->modes());
  score.wns = sta::delayAsFloat(sta->worstSlack(max));
  score.tns = sta::delayAsFloat(sta->totalNegativeSlack(max));
  score.hold = sta::delayAsFloat(sta->worstSlack(sta::MinMax::min()));
  // Mean of the worst tenth of the violating endpoints, summed in sorted
  // order so the value does not depend on endpoint iteration order.
  std::vector<float> violating;
  for (sta::Vertex* endpoint : sta->endpoints()) {
    const float slack = sta::delayAsFloat(sta->slack(endpoint, max));
    if (std::isfinite(slack) && slack < config_.setup_slack_margin) {
      violating.push_back(slack);
    }
  }
  std::ranges::sort(violating);
  const size_t decile = (violating.size() + 9) / 10;
  double sum = 0.0;
  for (size_t i = 0; i < decile; ++i) {
    sum += violating[i];
  }
  score.decile = decile > 0 ? static_cast<float>(sum / decile)
                            : config_.setup_slack_margin;
  score.insts
      = resizer_.block() != nullptr ? resizer_.block()->getInsts().size() : 0;
  score.over_area = resizer_.overMaxArea();
  score.valid = std::isfinite(score.wns) && std::isfinite(score.tns);
  return score;
}

float Optimizer::raceReferencePeriod() const
{
  // Shortest real clock of any mode; a virtual clock only when no real one.
  float real_period = 0.0f;
  float virtual_period = 0.0f;
  for (const sta::Mode* mode : resizer_.sta()->modes()) {
    for (const sta::Clock* clk : mode->sdc()->clocks()) {
      float& slot = clk->isVirtual() ? virtual_period : real_period;
      const float period = clk->period();
      if (period > 0.0f && (slot == 0.0f || period < slot)) {
        slot = period;
      }
    }
  }
  return real_period > 0.0f ? real_period : virtual_period;
}

bool Optimizer::reportRunResult(RepairSetupContext& setup_context,
                                const bool show_startpoint_metrics)
{
  // The closing row and the RSZ-62 verdict share one final WNS.
  RepairTargetCollector final_targets(&resizer_);
  final_targets.init(config_.setup_slack_margin,
                     setup_context.progress_header_show_startpoint_metrics);
  setup_context.final_wns = final_targets.getWns();
  const ProgressReporter progress(resizer_, committer_, setup_context);
  progress.printFinal(final_targets, show_startpoint_metrics);
  committer_.printTrackerFinalReports(
      setup_context.target_collector.getViolatingPins());
  return reportRepairSummary(setup_context);
}

bool Optimizer::reportRepairSummary(
    const RepairSetupContext& setup_context) const
{
  const ProfileScope profile("reporting");
  utl::Logger* logger = resizer_.logger();
  bool repaired = false;

  const int buffer_moves = committer_.summaryCommittedMoves(MoveType::kBuffer);
  const int size_up_moves = committer_.summaryCommittedMoves(MoveType::kSizeUp);
  const int size_down_fanout_moves
      = committer_.summaryCommittedMoves(MoveType::kSizeDownFanout);
  const int swap_pins_moves
      = committer_.summaryCommittedMoves(MoveType::kSwapPins);
  const int clone_moves = committer_.summaryCommittedMoves(MoveType::kClone);
  const int split_load_moves
      = committer_.summaryCommittedMoves(MoveType::kSplitLoad);
  const int unbuffer_moves
      = committer_.summaryCommittedMoves(MoveType::kUnbuffer);
  const int vt_swap_moves = committer_.summaryCommittedMoves(MoveType::kVtSwap);
  const int size_up_match_moves
      = committer_.summaryCommittedMoves(MoveType::kSizeUpMatch);
  const int reroute_moves
      = committer_.summaryCommittedMoves(MoveType::kReroute);
  const int buffer_to_inverters_moves
      = committer_.summaryCommittedMoves(MoveType::kBufferToInverters);

  if (unbuffer_moves > 0) {
    repaired = true;
    logger->info(utl::RSZ, 59, "Removed {} buffers.", unbuffer_moves);
  }
  if (buffer_moves > 0 || split_load_moves > 0) {
    repaired = true;
    if (split_load_moves == 0) {
      logger->info(utl::RSZ, 40, "Inserted {} buffers.", buffer_moves);
    } else {
      logger->info(utl::RSZ,
                   45,
                   "Inserted {} buffers, {} to split loads.",
                   buffer_moves + split_load_moves,
                   split_load_moves);
    }
  }
  if (buffer_to_inverters_moves > 0) {
    repaired = true;
    logger->info(utl::RSZ,
                 109,
                 "Replaced {} buffers with inverters.",
                 buffer_to_inverters_moves);
  }
  logger->metric("design__instance__count__setup_buffer",
                 buffer_moves + split_load_moves);
  if (size_up_moves + size_down_fanout_moves + size_up_match_moves
          + vt_swap_moves
      > 0) {
    repaired = true;
    logger->info(utl::RSZ,
                 51,
                 "Resized {} instances: {} up, {} up match, {} down, {} VT",
                 size_up_moves + size_up_match_moves + size_down_fanout_moves
                     + vt_swap_moves,
                 size_up_moves,
                 size_up_match_moves,
                 size_down_fanout_moves,
                 vt_swap_moves);
  }
  if (swap_pins_moves > 0) {
    repaired = true;
    logger->info(
        utl::RSZ, 43, "Swapped pins on {} instances.", swap_pins_moves);
  }
  if (clone_moves > 0) {
    repaired = true;
    logger->info(utl::RSZ, 49, "Cloned {} instances.", clone_moves);
  }
  if (reroute_moves > 0) {
    repaired = true;
    logger->info(
        utl::RSZ, 53, "Rerouted {} nets resistance-aware.", reroute_moves);
  }

  if (sta::fuzzyLess(setup_context.final_wns, config_.setup_slack_margin)) {
    repaired = true;
    logger->warn(utl::RSZ, 62, "Unable to repair all setup violations.");
  }
  if (resizer_.overMaxArea()) {
    logger->error(utl::RSZ, 25, "max utilization reached.");
  }

  return repaired;
}

// Single-endpoint setup repair (test/debug) - bypasses the phase pipeline.
bool Optimizer::repairSetup(const sta::Pin* const end_pin)
{
  if (end_pin == nullptr) {
    return false;
  }

  OptimizerRunConfig config;
  config.setup_slack_margin = 0.0;
  config.max_repairs_per_pass = 1;
  config.match_cell_footprint = resizer_.matchCellFootprint();
  config.sequence = {MoveType::kUnbuffer,
                     MoveType::kVtSwap,
                     MoveType::kSizeDownFanout,
                     MoveType::kSizeUp,
                     MoveType::kSwapPins,
                     MoveType::kBuffer,
                     MoveType::kClone,
                     MoveType::kSplitLoad};

  utl::SetAndRestore<bool> match_cell_footprint_override(
      resizer_.matchCellFootprint(), config.match_cell_footprint);
  resizer_.runRepairSetupPreamble();

  RepairSetupContext setup_context(resizer_);
  SetupLegacyBase policy(resizer_, committer_, setup_context, config);
  if (!policy.start()) {
    return false;
  }
  committer_.init();
  return policy.repairSetupPin(end_pin);
}

MoveCommitter& Optimizer::committer()
{
  return committer_;
}

}  // namespace rsz
