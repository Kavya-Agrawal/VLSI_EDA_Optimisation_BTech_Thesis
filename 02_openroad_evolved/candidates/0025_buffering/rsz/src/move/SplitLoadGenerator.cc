// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "SplitLoadGenerator.hh"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "MoveCandidate.hh"
#include "MoveGenerator.hh"
#include "OptimizerTypes.hh"
#include "SplitLoadCandidate.hh"
#include "db_sta/dbNetwork.hh"
#include "db_sta/dbSta.hh"
#include "odb/db.h"
#include "odb/geom.h"
#include "rsz/Resizer.hh"
#include "sta/Delay.hh"
#include "sta/Graph.hh"
#include "sta/GraphClass.hh"
#include "sta/Liberty.hh"
#include "sta/Network.hh"
#include "sta/NetworkClass.hh"
#include "sta/Path.hh"
#include "sta/Transition.hh"
#include "utl/Logger.h"

namespace rsz {

using utl::RSZ;

namespace {

// Stock split-load fanout floor (kept for the stock fallback).
constexpr int kSplitLoadMinFanout = 8;
// k-way shielding admits smaller nets (e.g. FA/XOR/register-Q stages).
constexpr int kShieldMinFanout = 5;
constexpr int kMaxShieldGroups = 3;
// Number of slack-gap positions considered as critical-group boundary.
constexpr size_t kMaxBoundaryCandidates = 12;
// Safety factor on the modelled buffer delay against a group's headroom.
constexpr float kHeadroomSafety = 1.25f;
using FanoutSlack = std::pair<sta::Vertex*, sta::Slack>;

bool resolveDriverPin(Resizer& resizer,
                      const Target& target,
                      const int min_fanout,
                      sta::Pin*& drvr_pin,
                      sta::Vertex*& drvr_vertex)
{
  if (!target.canBePathDriver()) {
    return false;
  }

  drvr_pin = target.resolvedPin(resizer);
  if (drvr_pin == nullptr) {
    return false;
  }
  if (target.fanout <= min_fanout) {
    debugPrint(resizer.logger(),
               RSZ,
               "split_load_move",
               2,
               "REJECT SplitLoadMove {}: Fanout {} <= {} min fanout",
               resizer.network()->pathName(drvr_pin),
               target.fanout,
               min_fanout);
    return false;
  }
  if (!resizer.okToBufferNet(drvr_pin)) {
    debugPrint(resizer.logger(),
               RSZ,
               "split_load_move",
               2,
               "REJECT SplitLoadMove {}: Not OK to buffer net",
               resizer.network()->pathName(drvr_pin));
    return false;
  }

  drvr_vertex = target.vertex(resizer);
  return drvr_vertex != nullptr;
}

std::vector<FanoutSlack> collectRankedFanoutSlacks(Resizer& resizer,
                                                   const Target& target,
                                                   sta::Vertex* drvr_vertex)
{
  std::vector<FanoutSlack> fanout_slacks;
  const sta::Path* driver_path = target.driverPath(resizer);
  const sta::RiseFall* rf = driver_path != nullptr
                                ? driver_path->transition(resizer.staState())
                                : nullptr;
  if (rf == nullptr) {
    return fanout_slacks;
  }

  const sta::Slack drvr_slack
      = resizer.sta()->slack(drvr_vertex, resizer.maxAnalysisMode());
  sta::VertexOutEdgeIterator edge_iter(drvr_vertex, resizer.graph());
  while (edge_iter.hasNext()) {
    sta::Edge* edge = edge_iter.next();
    if (!edge->isWire()) {
      continue;
    }

    sta::Vertex* fanout_vertex = edge->to(resizer.graph());
    const sta::Slack fanout_slack
        = resizer.sta()->slack(fanout_vertex, rf, resizer.maxAnalysisMode());
    fanout_slacks.emplace_back(fanout_vertex, fanout_slack - drvr_slack);
  }

  std::ranges::sort(fanout_slacks,
                    [&resizer](const FanoutSlack& lhs, const FanoutSlack& rhs) {
                      return lhs.second > rhs.second
                             || (lhs.second == rhs.second
                                 && resizer.network()->pathNameLess(
                                     lhs.first->pin(), rhs.first->pin()));
                    });
  return fanout_slacks;
}

std::unique_ptr<sta::PinSet> chooseSplitLoads(
    Resizer& resizer,
    const std::vector<FanoutSlack>& fanout_slacks)
{
  auto load_pins = std::make_unique<sta::PinSet>(resizer.network());
  const int split_index = fanout_slacks.size() / 2;
  for (int i = 0; i < split_index; ++i) {
    sta::Pin* split_pin = fanout_slacks[i].first->pin();
    if (!resizer.network()->isTopLevelPort(split_pin)) {
      load_pins->insert(split_pin);
    }
  }
  return load_pins;
}

// === Slack-gap k-way shielding plan =======================================

struct ShieldSink
{
  sta::Pin* pin{nullptr};
  float rel_slack{0.0f};  // sink slack minus driver slack
  float cap{0.0f};
};

struct PlannedGroup
{
  size_t begin{0};  // [begin, end) into the ascending shieldable sinks
  size_t end{0};
  sta::LibertyCell* cell{nullptr};
};

struct ShieldPlan
{
  std::vector<PlannedGroup> groups;
  double gain{0.0};
};

// Split [begin, end) into `parts` groups at its largest slack gaps.
std::vector<std::pair<size_t, size_t>> splitAtLargestGaps(
    const std::vector<ShieldSink>& sinks,
    const size_t begin,
    const size_t end,
    const int parts)
{
  std::vector<std::pair<size_t, size_t>> ranges;
  if (parts <= 1 || end - begin < static_cast<size_t>(parts)) {
    if (parts <= 1) {
      ranges.emplace_back(begin, end);
    }
    return ranges;
  }
  // Gap at index i is between sinks i-1 and i.
  std::vector<std::pair<float, size_t>> gaps;
  for (size_t i = begin + 1; i < end; ++i) {
    gaps.emplace_back(sinks[i].rel_slack - sinks[i - 1].rel_slack, i);
  }
  std::ranges::stable_sort(gaps, [](const auto& a, const auto& b) {
    if (a.first != b.first) {
      return a.first > b.first;
    }
    return a.second < b.second;
  });
  std::vector<size_t> cuts;
  for (int k = 0; k < parts - 1; ++k) {
    cuts.push_back(gaps[k].second);
  }
  std::ranges::sort(cuts);
  size_t prev = begin;
  for (const size_t cut : cuts) {
    ranges.emplace_back(prev, cut);
    prev = cut;
  }
  ranges.emplace_back(prev, end);
  return ranges;
}

}  // namespace

SplitLoadGenerator::SplitLoadGenerator(const GeneratorContext& context)
    : MoveGenerator(context), stats_(std::make_shared<KwayShieldStats>())
{
}

SplitLoadGenerator::~SplitLoadGenerator()
{
  int64_t kept = 0;
  int64_t kept_k2plus = 0;
  int64_t kept_regq = 0;
  sta::Network* network = resizer_.network();
  if (network != nullptr) {
    for (const auto& [name, info] : stats_->inserted) {
      if (network->findInstance(name) == nullptr) {
        continue;
      }
      ++kept;
      kept_k2plus += info.k2plus ? 1 : 0;
      kept_regq += info.regq ? 1 : 0;
    }
  }
  utl::Logger* logger = resizer_.logger();
  logger->report("RSZ_EVOLVE kway_shield_targets_examined fired={}",
                 stats_->targets_examined);
  logger->report("RSZ_EVOLVE kway_shield_plans_feasible fired={}",
                 stats_->plans_feasible);
  logger->report("RSZ_EVOLVE kway_shield_plans_k2plus fired={}",
                 stats_->plans_k2plus);
  logger->report("RSZ_EVOLVE kway_shield_plans_regq fired={}",
                 stats_->plans_regq);
  logger->report("RSZ_EVOLVE kway_shield_partition_differs_stock fired={}",
                 stats_->partition_differs_stock);
  logger->report("RSZ_EVOLVE kway_shield_stock_fallback fired={}",
                 stats_->stock_fallback);
  logger->report("RSZ_EVOLVE kway_shield_moves_committed fired={}",
                 stats_->candidates_applied_moves);
  logger->report("RSZ_EVOLVE kway_shield_buffers_inserted fired={}",
                 stats_->buffers_inserted);
  logger->report("RSZ_EVOLVE kway_shield_buffers_applied fired={}", kept);
  logger->report("RSZ_EVOLVE kway_shield_k2plus_applied fired={}",
                 kept_k2plus);
  logger->report("RSZ_EVOLVE kway_shield_regq_applied fired={}", kept_regq);
}

const std::vector<sta::LibertyCell*>& SplitLoadGenerator::bufferAlternatives()
{
  if (buffer_alternatives_ready_) {
    return buffer_alternatives_;
  }
  buffer_alternatives_ready_ = true;
  sta::LibertyCellSeq buffers;
  resizer_.getBufferList(buffers);
  std::vector<std::pair<float, sta::LibertyCell*>> by_strength;
  for (sta::LibertyCell* b : buffers) {
    sta::LibertyPort *in = nullptr, *out = nullptr;
    b->bufferPorts(in, out);
    if (b->dontUse() || in == nullptr || out == nullptr) {
      continue;
    }
    by_strength.emplace_back(out->driveResistance(), b);
  }
  // Weakest (highest drive resistance) first.
  std::ranges::stable_sort(by_strength, [](const auto& a, const auto& b) {
    if (a.first != b.first) {
      return a.first > b.first;
    }
    return std::string(a.second->name()) < std::string(b.second->name());
  });
  auto add = [this](sta::LibertyCell* c) {
    if (c != nullptr && std::ranges::find(buffer_alternatives_, c)
                            == buffer_alternatives_.end()) {
      buffer_alternatives_.push_back(c);
    }
  };
  add(resizer_.lowestDriveBufferCell());
  const size_t n = by_strength.size();
  if (n > 0) {
    for (const size_t idx : {n / 4, n / 2, (3 * n) / 4}) {
      add(by_strength[std::min(idx, n - 1)].second);
    }
  }
  return buffer_alternatives_;
}

std::vector<std::unique_ptr<MoveCandidate>> SplitLoadGenerator::generate(
    const Target& target)
{
  std::vector<std::unique_ptr<MoveCandidate>> candidates;
  sta::Pin* drvr_pin = nullptr;
  sta::Vertex* drvr_vertex = nullptr;
  if (!resolveDriverPin(
          resizer_, target, kShieldMinFanout, drvr_pin, drvr_vertex)) {
    return candidates;
  }
  const bool stock_eligible = target.fanout > kSplitLoadMinFanout;

  std::vector<FanoutSlack> fanout_slacks
      = collectRankedFanoutSlacks(resizer_, target, drvr_vertex);
  if (fanout_slacks.empty()) {
    return candidates;
  }

  odb::dbNet* db_drvr_net = nullptr;
  odb::dbModNet* db_mod_drvr_net = nullptr;
  resizer_.dbNetwork()->net(drvr_pin, db_drvr_net, db_mod_drvr_net);
  sta::Net* drvr_net = resizer_.dbNetwork()->dbToSta(db_drvr_net);
  if (drvr_net == nullptr) {
    return candidates;
  }
  sta::Network* network = resizer_.network();
  ++stats_->targets_examined;

  // --- Measured sink data, ascending slack (most critical first) ----------
  float max_finite = -std::numeric_limits<float>::infinity();
  float ref_slack = std::numeric_limits<float>::infinity();
  for (const auto& [v, s] : fanout_slacks) {
    const float rel = sta::delayAsFloat(s);
    if (std::isfinite(rel)) {
      max_finite = std::max(max_finite, rel);
      ref_slack = std::min(ref_slack, rel);
    }
  }
  std::vector<ShieldSink> sinks;
  bool fixed_on_driver = false;  // ports / clock pins stay on the driver
  if (std::isfinite(max_finite)) {
    for (const auto& [v, s] : fanout_slacks) {
      sta::Pin* pin = v->pin();
      if (network->isTopLevelPort(pin) || v->isRegClk()) {
        fixed_on_driver = true;
        continue;
      }
      float rel = sta::delayAsFloat(s);
      if (!std::isfinite(rel)) {
        // Unconstrained sink: most tolerant of all.
        rel = max_finite + 1e-9f;
      }
      const sta::LibertyPort* port = network->libertyPort(pin);
      const float cap = port != nullptr ? port->capacitance() : 0.0f;
      sinks.push_back({pin, rel, cap});
    }
  }
  // fanout_slacks is descending; reverse to ascending (ties stay by name).
  std::ranges::reverse(sinks);

  // --- Driver strength ----------------------------------------------------
  const sta::LibertyPort* drvr_port = network->libertyPort(drvr_pin);
  const float drvr_res
      = drvr_port != nullptr ? drvr_port->driveResistance() : 0.0f;
  const sta::Instance* drvr_inst = network->instance(drvr_pin);
  const sta::LibertyCell* drvr_cell
      = drvr_inst != nullptr ? network->libertyCell(drvr_inst) : nullptr;
  const bool regq = drvr_cell != nullptr && drvr_cell->hasSequentials();

  // --- Plan search: critical boundary x number of shield groups x cell ----
  ShieldPlan best;
  const std::vector<sta::LibertyCell*>& cells = bufferAlternatives();
  const sta::Scene* scene = target.activeScene(resizer_);
  const sta::MinMax* max_mm = resizer_.maxAnalysisMode();
  const size_t n = sinks.size();
  if (n >= 2 && drvr_res > 0.0f && !cells.empty() && scene != nullptr
      && std::isfinite(ref_slack)) {
    // Boundary candidates: positions of the largest slack gaps.
    std::vector<std::pair<float, size_t>> boundaries;
    if (fixed_on_driver) {
      boundaries.emplace_back(std::numeric_limits<float>::infinity(), 0);
    }
    for (size_t i = 1; i < n; ++i) {
      boundaries.emplace_back(sinks[i].rel_slack - sinks[i - 1].rel_slack, i);
    }
    std::ranges::stable_sort(boundaries, [](const auto& a, const auto& b) {
      if (a.first != b.first) {
        return a.first > b.first;
      }
      return a.second < b.second;
    });
    if (boundaries.size() > kMaxBoundaryCandidates) {
      boundaries.resize(kMaxBoundaryCandidates);
    }
    std::ranges::sort(boundaries, [](const auto& a, const auto& b) {
      return a.second < b.second;
    });

    for (const auto& boundary : boundaries) {
      const size_t c = boundary.second;
      for (int m = 1; m <= kMaxShieldGroups; ++m) {
        const auto ranges = splitAtLargestGaps(sinks, c, n, m);
        if (static_cast<int>(ranges.size()) != m) {
          continue;
        }
        ShieldPlan plan;
        double removed = 0.0;
        bool feasible = true;
        for (const auto& [b, e] : ranges) {
          float group_cap = 0.0f;
          for (size_t i = b; i < e; ++i) {
            group_cap += sinks[i].cap;
          }
          const float headroom = sinks[b].rel_slack - ref_slack;
          // Cheapest-input feasible cell: weakest first, keep smallest Cin.
          sta::LibertyCell* pick = nullptr;
          float pick_cin = std::numeric_limits<float>::infinity();
          for (sta::LibertyCell* cell : cells) {
            sta::LibertyPort *in = nullptr, *out = nullptr;
            cell->bufferPorts(in, out);
            if (in == nullptr) {
              continue;
            }
            const float pen
                = resizer_.bufferDelay(cell, group_cap, scene, max_mm);
            if (!(headroom >= kHeadroomSafety * pen)) {
              continue;
            }
            if (in->capacitance() < pick_cin) {
              pick_cin = in->capacitance();
              pick = cell;
            }
          }
          if (pick == nullptr) {
            feasible = false;
            break;
          }
          removed += group_cap - pick_cin;
          plan.groups.push_back({b, e, pick});
        }
        if (!feasible) {
          continue;
        }
        plan.gain = static_cast<double>(drvr_res) * removed;
        if (plan.gain > 0.0 && plan.gain > best.gain) {
          best = std::move(plan);
        }
      }
    }
  }

  if (!best.groups.empty()) {
    ++stats_->plans_feasible;
    if (best.groups.size() >= 2) {
      ++stats_->plans_k2plus;
    }
    if (regq) {
      ++stats_->plans_regq;
    }
    std::vector<ShieldGroup> groups;
    sta::PinSet shielded(network);
    for (const PlannedGroup& g : best.groups) {
      ShieldGroup group;
      group.buffer_cell = g.cell;
      group.load_pins = std::make_unique<sta::PinSet>(network);
      int64_t sx = 0;
      int64_t sy = 0;
      for (size_t i = g.begin; i < g.end; ++i) {
        group.load_pins->insert(sinks[i].pin);
        shielded.insert(sinks[i].pin);
        const odb::Point p = resizer_.dbNetwork()->location(sinks[i].pin);
        sx += p.x();
        sy += p.y();
      }
      const int64_t cnt = static_cast<int64_t>(g.end - g.begin);
      group.loc = odb::Point(static_cast<int>(sx / cnt),
                             static_cast<int>(sy / cnt));
      groups.push_back(std::move(group));
    }
    // Does this differ from what the stock split would have done?
    std::unique_ptr<sta::PinSet> stock_pins
        = chooseSplitLoads(resizer_, fanout_slacks);
    bool differs = !stock_eligible || best.groups.size() >= 2
                   || stock_pins->size() != shielded.size();
    if (!differs) {
      for (const sta::Pin* p : *stock_pins) {
        if (!shielded.contains(p)) {
          differs = true;
          break;
        }
      }
    }
    if (differs) {
      ++stats_->partition_differs_stock;
    }
    candidates.push_back(std::make_unique<SplitLoadCandidate>(
        resizer_, target, drvr_net, std::move(groups), regq, stats_));
  }

  // Stock half split as fallback (only where stock would have acted).
  if (!stock_eligible) {
    return candidates;
  }
  std::unique_ptr<sta::PinSet> load_pins
      = chooseSplitLoads(resizer_, fanout_slacks);
  sta::LibertyCell* buffer_cell = resizer_.lowestDriveBufferCell();
  if (load_pins->empty() || buffer_cell == nullptr) {
    return candidates;
  }
  if (candidates.empty()) {
    ++stats_->stock_fallback;
  }
  const odb::Point drvr_loc = resizer_.dbNetwork()->location(drvr_pin);
  candidates.push_back(std::make_unique<SplitLoadCandidate>(
      resizer_, target, drvr_net, buffer_cell, drvr_loc, std::move(load_pins)));
  return candidates;
}

}  // namespace rsz
