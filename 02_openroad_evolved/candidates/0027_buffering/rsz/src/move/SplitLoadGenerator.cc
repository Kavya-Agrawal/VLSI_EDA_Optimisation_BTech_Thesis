// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "SplitLoadGenerator.hh"

#include <algorithm>
#include <cmath>
#include <cstdint>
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

constexpr int kSplitLoadMinFanout = 8;
// Balanced fanout-tree decomposition of equi-critical drivers.
constexpr int kDecompMinSinks = 6;
constexpr float kEquiCriticalFraction = 0.2f;
using FanoutSlack = std::pair<sta::Vertex*, sta::Slack>;

bool resolveDriverPin(Resizer& resizer,
                      const Target& target,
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
  // Drivers with kDecompMinSinks..kSplitLoadMinFanout sinks are only used for
  // the fanout-tree decomposition; generate() applies the stock bound.
  if (target.fanout < kDecompMinSinks) {
    debugPrint(resizer.logger(),
               RSZ,
               "split_load_move",
               2,
               "REJECT SplitLoadMove {}: Fanout {} < {} min fanout",
               resizer.network()->pathName(drvr_pin),
               target.fanout,
               kDecompMinSinks);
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

// Delay of the driver stage on the selected path (input pin -> driver pin),
// i.e. the gate delay at its present load.  Returns 0 when unknown.
float driverStageDelay(Resizer& resizer, const Target& target)
{
  const sta::Path* driver_path = target.driverPath(resizer);
  const sta::Path* input_path = target.inputPath(resizer);
  if (driver_path == nullptr || input_path == nullptr) {
    return 0.0f;
  }
  const float delay = sta::delayAsFloat(driver_path->arrival())
                      - sta::delayAsFloat(input_path->arrival());
  return delay > 0.0f ? delay : 0.0f;
}

// True when every sink of the driver is (nearly) equally critical: the spread
// of sink slacks is below kEquiCriticalFraction of the driver stage delay, so
// there is no tolerant subset for split-load shielding to isolate.
bool isEquiCritical(const std::vector<FanoutSlack>& fanout_slacks,
                    const float stage_delay)
{
  if (fanout_slacks.size() < 2 || !(stage_delay > 0.0f)) {
    return false;
  }
  // fanout_slacks is sorted by decreasing slack.
  const float spread = sta::delayAsFloat(fanout_slacks.front().second)
                       - sta::delayAsFloat(fanout_slacks.back().second);
  return spread < kEquiCriticalFraction * stage_delay;
}

struct SinkLoc
{
  sta::Pin* pin;
  odb::Point loc;
};

// Balanced geometric partition of the sinks into k = ceil(sqrt(n)) clusters
// of (near) equal size: ceil(sqrt(k)) vertical strips by x, each strip cut
// into clusters by y.  Singleton clusters stay on the driver.  All orders are
// broken by pin path name, so the result is deterministic.
void buildDecompClusters(Resizer& resizer,
                         const std::vector<FanoutSlack>& fanout_slacks,
                         std::vector<std::vector<sta::Pin*>>& clusters,
                         std::vector<odb::Point>& cluster_locs)
{
  sta::Network* network = resizer.network();
  std::vector<SinkLoc> sinks;
  sinks.reserve(fanout_slacks.size());
  for (const FanoutSlack& fanout_slack : fanout_slacks) {
    sta::Pin* pin = fanout_slack.first->pin();
    if (network->isTopLevelPort(pin)) {
      continue;
    }
    sinks.push_back({pin, resizer.dbNetwork()->location(pin)});
  }
  const int n = static_cast<int>(sinks.size());
  if (n < kDecompMinSinks) {
    return;
  }
  const int k = static_cast<int>(std::ceil(std::sqrt(static_cast<double>(n))));
  const int strips
      = static_cast<int>(std::ceil(std::sqrt(static_cast<double>(k))));

  auto less_xy = [network](const SinkLoc& a, const SinkLoc& b) {
    if (a.loc.x() != b.loc.x()) {
      return a.loc.x() < b.loc.x();
    }
    if (a.loc.y() != b.loc.y()) {
      return a.loc.y() < b.loc.y();
    }
    return network->pathNameLess(a.pin, b.pin);
  };
  auto less_yx = [network](const SinkLoc& a, const SinkLoc& b) {
    if (a.loc.y() != b.loc.y()) {
      return a.loc.y() < b.loc.y();
    }
    if (a.loc.x() != b.loc.x()) {
      return a.loc.x() < b.loc.x();
    }
    return network->pathNameLess(a.pin, b.pin);
  };
  std::ranges::sort(sinks, less_xy);

  int cum_clusters = 0;
  for (int s = 0; s < strips; ++s) {
    const int strip_clusters = k / strips + (s < k % strips ? 1 : 0);
    if (strip_clusters == 0) {
      continue;
    }
    const int begin = static_cast<int>(static_cast<int64_t>(n) * cum_clusters
                                       / k);
    cum_clusters += strip_clusters;
    const int end = static_cast<int>(static_cast<int64_t>(n) * cum_clusters
                                     / k);
    std::sort(sinks.begin() + begin, sinks.begin() + end, less_yx);
    const int m = end - begin;
    for (int j = 0; j < strip_clusters; ++j) {
      const int cb = begin + m * j / strip_clusters;
      const int ce = begin + m * (j + 1) / strip_clusters;
      if (ce - cb < 2) {
        continue;
      }
      std::vector<sta::Pin*> cluster;
      int64_t sum_x = 0;
      int64_t sum_y = 0;
      for (int i = cb; i < ce; ++i) {
        cluster.push_back(sinks[i].pin);
        sum_x += sinks[i].loc.x();
        sum_y += sinks[i].loc.y();
      }
      const int64_t size = ce - cb;
      cluster_locs.emplace_back(static_cast<int>(sum_x / size),
                                static_cast<int>(sum_y / size));
      clusters.push_back(std::move(cluster));
    }
  }
  // A single buffered cluster would just move the whole load one stage down.
  if (clusters.size() < 2) {
    clusters.clear();
    cluster_locs.clear();
  }
}

}  // namespace

SplitLoadGenerator::SplitLoadGenerator(const GeneratorContext& context)
    : MoveGenerator(context),
      decomp_stats_(std::make_unique<FanoutDecompStats>())
{
}

SplitLoadGenerator::~SplitLoadGenerator()
{
  reportDecompStats();
}

void SplitLoadGenerator::reportDecompStats() const
{
  // A tree counts as applied when its buffers still exist, i.e. it was not
  // rolled back by an endpoint or round journal.
  int64_t trees_kept = 0;
  int64_t buffers_kept = 0;
  odb::dbBlock* block = resizer_.block();
  if (block != nullptr) {
    for (const std::vector<std::string>& tree : decomp_stats_->tree_buffers) {
      int64_t alive = 0;
      for (const std::string& name : tree) {
        if (block->findInst(name.c_str()) != nullptr) {
          ++alive;
        }
      }
      if (alive > 0) {
        ++trees_kept;
        buffers_kept += alive;
      }
    }
  }
  utl::Logger* logger = resizer_.logger();
  logger->report("RSZ_EVOLVE decomp_drivers_examined fired={}",
                 decomp_stats_->examined);
  logger->report("RSZ_EVOLVE decomp_equicritical fired={}",
                 decomp_stats_->equicritical);
  logger->report("RSZ_EVOLVE decomp_trees_committed fired={}",
                 decomp_stats_->trees_committed);
  logger->report("RSZ_EVOLVE decomp_buffers_inserted fired={}",
                 decomp_stats_->buffers_inserted);
  logger->report("RSZ_EVOLVE decomp_trees_applied fired={}", trees_kept);
  logger->report("RSZ_EVOLVE decomp_buffers_applied fired={}", buffers_kept);
}

std::vector<std::unique_ptr<MoveCandidate>> SplitLoadGenerator::generate(
    const Target& target)
{
  std::vector<std::unique_ptr<MoveCandidate>> candidates;
  sta::Pin* drvr_pin = nullptr;
  sta::Vertex* drvr_vertex = nullptr;
  if (!resolveDriverPin(resizer_, target, drvr_pin, drvr_vertex)) {
    return candidates;
  }

  std::vector<FanoutSlack> fanout_slacks
      = collectRankedFanoutSlacks(resizer_, target, drvr_vertex);
  if (fanout_slacks.empty()) {
    return candidates;
  }

  // Equi-critical drivers: balanced geometric fanout-tree decomposition
  // instead of the slack-sorted median split.
  ++decomp_stats_->examined;
  if (isEquiCritical(fanout_slacks, driverStageDelay(resizer_, target))) {
    std::vector<std::vector<sta::Pin*>> clusters;
    std::vector<odb::Point> cluster_locs;
    buildDecompClusters(resizer_, fanout_slacks, clusters, cluster_locs);
    sta::LibertyCell* buffer_cell = resizer_.lowestDriveBufferCell();
    odb::dbNet* db_drvr_net = nullptr;
    odb::dbModNet* db_mod_drvr_net = nullptr;
    resizer_.dbNetwork()->net(drvr_pin, db_drvr_net, db_mod_drvr_net);
    sta::Net* drvr_net = resizer_.dbNetwork()->dbToSta(db_drvr_net);
    if (!clusters.empty() && buffer_cell != nullptr && drvr_net != nullptr) {
      ++decomp_stats_->equicritical;
      candidates.push_back(
          std::make_unique<SplitLoadCandidate>(resizer_,
                                               target,
                                               drvr_net,
                                               buffer_cell,
                                               std::move(clusters),
                                               std::move(cluster_locs),
                                               decomp_stats_.get()));
      return candidates;
    }
  }
  if (target.fanout <= kSplitLoadMinFanout) {
    return candidates;
  }

  std::unique_ptr<sta::PinSet> load_pins
      = chooseSplitLoads(resizer_, fanout_slacks);
  if (load_pins->empty()) {
    return candidates;
  }

  sta::LibertyCell* buffer_cell = resizer_.lowestDriveBufferCell();
  odb::dbNet* db_drvr_net = nullptr;
  odb::dbModNet* db_mod_drvr_net = nullptr;
  resizer_.dbNetwork()->net(drvr_pin, db_drvr_net, db_mod_drvr_net);
  sta::Net* drvr_net = resizer_.dbNetwork()->dbToSta(db_drvr_net);
  if (buffer_cell == nullptr || drvr_net == nullptr) {
    return candidates;
  }

  const odb::Point drvr_loc = resizer_.dbNetwork()->location(drvr_pin);
  candidates.push_back(std::make_unique<SplitLoadCandidate>(
      resizer_, target, drvr_net, buffer_cell, drvr_loc, std::move(load_pins)));
  return candidates;
}

}  // namespace rsz
