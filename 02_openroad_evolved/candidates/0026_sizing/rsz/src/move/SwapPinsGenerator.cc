// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "SwapPinsGenerator.hh"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <map>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "MoveCommitter.hh"
#include "MoveGenerator.hh"
#include "OptimizerTypes.hh"
#include "SwapPinsCandidate.hh"
#include "SwapPinsEquivalence.hh"
#include "db_sta/dbSta.hh"
#include "rsz/Resizer.hh"
#include "sta/ArcDelayCalc.hh"
#include "sta/Delay.hh"
#include "sta/Graph.hh"
#include "sta/GraphDelayCalc.hh"
#include "sta/Liberty.hh"
#include "sta/LibertyClass.hh"
#include "sta/Network.hh"
#include "sta/NetworkClass.hh"
#include "sta/Path.hh"
#include "sta/PortDirection.hh"
#include "sta/Scene.hh"
#include "sta/Sta.hh"
#include "sta/TimingArc.hh"
#include "sta/TimingRole.hh"
#include "sta/Transition.hh"
#include "utl/Logger.h"

namespace rsz {

using utl::RSZ;

namespace {

// Largest equivalence class whose assignments are enumerated (4! = 24).
constexpr size_t kMaxPermPorts = 4;
// Arrivals/requireds beyond this magnitude (s) are STA "unconstrained" values.
constexpr float kTimeSentinel = 1e6f;
// Arrival used for an input no signal reaches: never the latest one.
constexpr float kUnreached = -kTimeSentinel;
// Slack differences below this (s) are treated as ties.
constexpr float kSlackEps = 0.1e-12f;
// Weight of the summed-negative-slack term in the candidate score.
constexpr float kTnsWeight = 0.1f;

float finiteTime(const float value, const float fallback)
{
  return (std::isfinite(value) && std::fabs(value) < kTimeSentinel) ? value
                                                                    : fallback;
}

}  // namespace

SwapPinsGenerator::SwapPinsGenerator(const GeneratorContext& context)
    : MoveGenerator(context)
{
}

SwapPinsGenerator::~SwapPinsGenerator()
{
  // A permutation counts as applied only if the netlist still holds it now,
  // i.e. it was neither rolled back by the journal nor overwritten later.
  int64_t kept = 0;
  sta::Network* network = resizer_.network();
  if (network != nullptr) {
    std::map<std::string, size_t> last_record;
    for (size_t i = 0; i < perm_records_.size(); ++i) {
      last_record[perm_records_[i].inst_name] = i;
    }
    for (const auto& [name, index] : last_record) {
      const SwapPinsCandidate::PermutationRecord& record
          = perm_records_[index];
      const sta::Instance* inst = network->findInstance(name.c_str());
      if (inst == nullptr) {
        continue;
      }
      bool intact = !record.port_nets.empty();
      for (const auto& [port_name, net_name] : record.port_nets) {
        const sta::Pin* pin = network->findPin(inst, port_name.c_str());
        const sta::Net* net = pin != nullptr ? network->net(pin) : nullptr;
        if (net == nullptr || net_name != network->pathName(net)) {
          intact = false;
          break;
        }
      }
      if (intact) {
        ++kept;
      }
    }
  }
  utl::Logger* logger = resizer_.logger();
  if (logger == nullptr) {
    return;
  }
  logger->report("RSZ_EVOLVE pin_perm_cells_evaluated fired={}",
                 perm_cells_evaluated_);
  logger->report("RSZ_EVOLVE pin_perm_assignments_scored fired={}",
                 perm_assignments_scored_);
  logger->report("RSZ_EVOLVE pin_perm_candidates fired={}", perm_candidates_);
  logger->report("RSZ_EVOLVE pin_perm_multi_swap_candidates fired={}",
                 perm_multi_swap_candidates_);
  logger->report("RSZ_EVOLVE cells_changed_vs_stock_choice fired={}",
                 perm_differs_from_stock_);
  logger->report("RSZ_EVOLVE pin_perm_vetoed_stock_swap fired={}",
                 perm_vetoed_stock_swap_);
  logger->report("RSZ_EVOLVE pin_perm_moves_committed fired={}",
                 static_cast<int64_t>(perm_records_.size()));
  logger->report("RSZ_EVOLVE pin_perm_applied fired={}", kept);
}

bool SwapPinsGenerator::isApplicable(const Target& target) const
{
  return MoveGenerator::isApplicable(target) && target.path_index > 0;
}

std::vector<std::unique_ptr<MoveCandidate>> SwapPinsGenerator::generate(
    const Target& target)
{
  if (!isApplicable(target)) {
    return {};
  }

  return buildCandidates(target);
}

bool SwapPinsGenerator::resolveDriverContext(const Target& target,
                                             sta::Pin*& drvr_pin,
                                             sta::Instance*& drvr,
                                             sta::LibertyPort*& drvr_port,
                                             const sta::Scene*& scene,
                                             const sta::MinMax*& min_max) const
{
  drvr_pin = target.driver_pin;
  if (drvr_pin == nullptr) {
    drvr_pin = target.endpoint_path->pin(resizer_.staState());
  }
  if (drvr_pin == nullptr) {
    return false;
  }

  drvr_port = resizer_.network()->libertyPort(drvr_pin);
  if (drvr_port == nullptr) {
    return false;
  }

  sta::LibertyCell* cell = drvr_port->libertyCell();
  if (cell == nullptr || cell->isBuffer() || cell->isInverter()) {
    return false;
  }

  drvr = resizer_.network()->instance(drvr_pin);
  scene = target.activeScene(resizer_);
  min_max = target.minMax(resizer_);
  return drvr != nullptr;
}

std::vector<std::unique_ptr<MoveCandidate>> SwapPinsGenerator::buildCandidates(
    const Target& target) const
{
  std::vector<std::unique_ptr<MoveCandidate>> candidates;
  sta::Pin* drvr_pin = nullptr;
  sta::Instance* drvr = nullptr;
  sta::LibertyPort* drvr_port = nullptr;
  const sta::Scene* scene = nullptr;
  const sta::MinMax* min_max = nullptr;
  if (!resolveDriverContext(
          target, drvr_pin, drvr, drvr_port, scene, min_max)) {
    return candidates;
  }
  if (resizer_.dontTouch(drvr)) {
    debugPrint(resizer_.logger(),
               RSZ,
               "swap_pins_move",
               2,
               "REJECT SwapPinsMove {}: {} is \"don't touch\"",
               resizer_.network()->pathName(drvr_pin),
               resizer_.network()->pathName(drvr));
    return candidates;
  }
  if (committer_.hasMoves(MoveType::kSwapPins, drvr)) {
    debugPrint(resizer_.logger(),
               RSZ,
               "swap_pins_move",
               2,
               "REJECT SwapPinsMove {}: Already swapped {}",
               resizer_.network()->pathName(drvr_pin),
               resizer_.network()->pathName(drvr));
    return candidates;
  }

  const float load_cap
      = resizer_.sta()->graphDelayCalc()->loadCap(drvr_pin, scene, min_max);

  sta::LibertyPort* input_port = nullptr;
  if (!loadInputPort(target, input_port)) {
    return candidates;
  }

  // Stock choice: the single swap of the critical input onto the fastest
  // arc of the current output.  Kept as the reference decision and as the
  // fallback when the permutation model cannot be built.
  sta::LibertyPort* swap_port = nullptr;
  float current_delay = 0.0f;
  float swap_delay = 0.0f;
  const bool stock_swaps = selectSwapPort(drvr,
                                          drvr_port,
                                          input_port,
                                          scene,
                                          min_max,
                                          load_cap,
                                          swap_port,
                                          current_delay,
                                          swap_delay);

  const LibertyPortVec& equiv_ports
      = equivPorts(drvr_port->libertyCell(), input_port);
  bool model_built = false;
  std::unique_ptr<MoveCandidate> perm
      = buildPermutationCandidate(target,
                                  drvr,
                                  drvr_port,
                                  input_port,
                                  equiv_ports,
                                  stock_swaps ? swap_port : nullptr,
                                  scene,
                                  min_max,
                                  model_built);
  if (model_built) {
    if (perm != nullptr) {
      candidates.push_back(std::move(perm));
    } else if (stock_swaps) {
      // The measured multi-output model predicts the stock swap does not
      // improve the worst slack (or TNS) at the cell outputs.
      ++perm_vetoed_stock_swap_;
    }
    return candidates;
  }

  if (!stock_swaps) {
    return candidates;
  }
  candidates.push_back(std::make_unique<SwapPinsCandidate>(resizer_,
                                                           target,
                                                           drvr,
                                                           drvr_port,
                                                           input_port,
                                                           swap_port,
                                                           current_delay,
                                                           swap_delay));
  return candidates;
}

const SwapPinsGenerator::LibertyPortVec& SwapPinsGenerator::equivPorts(
    const sta::LibertyCell* cell,
    sta::LibertyPort* input_port) const
{
  std::pair<EquivPinMap::iterator, bool> equiv_ports_entry
      = equiv_pin_map_.try_emplace(input_port);
  if (equiv_ports_entry.second) {
    equiv_ports_entry.first->second
        = equivalentSwapInputs(resizer_.logger(), cell, input_port);
  }
  return equiv_ports_entry.first->second;
}

std::unique_ptr<MoveCandidate> SwapPinsGenerator::buildPermutationCandidate(
    const Target& target,
    sta::Instance* drvr,
    sta::LibertyPort* drvr_port,
    sta::LibertyPort* input_port,
    const LibertyPortVec& equiv_ports,
    sta::LibertyPort* stock_swap,
    const sta::Scene* scene,
    const sta::MinMax* min_max,
    bool& model_built) const
{
  model_built = false;
  sta::LibertyCell* cell = drvr_port->libertyCell();
  LibertyPortVec cls;
  cls.push_back(input_port);
  for (sta::LibertyPort* port : equiv_ports) {
    if (port != input_port && port->direction()->isInput()) {
      cls.push_back(port);
    }
  }
  std::ranges::sort(
      cls, {}, [](const sta::LibertyPort* port) { return port->id(); });
  const size_t n = cls.size();
  if (n < 2 || n > kMaxPermPorts) {
    return nullptr;
  }

  sta::Network* network = resizer_.network();
  sta::Graph* graph = resizer_.graph();
  sta::dbSta* dbsta = resizer_.sta();
  const sta::SceneSeq scenes({const_cast<sta::Scene*>(scene)});
  const std::array<const sta::RiseFall*, 2> rfs{sta::RiseFall::rise(),
                                                sta::RiseFall::fall()};

  // Measured timing of the signal arriving at an input pin.
  struct InputData
  {
    std::array<float, 2> arr{kUnreached, kUnreached};
    std::array<float, 2> slew{0.0f, 0.0f};
  };
  auto measureInput = [&](const sta::Pin* pin, InputData& data) {
    sta::Vertex* vertex = graph->pinLoadVertex(pin);
    if (vertex == nullptr) {
      return false;
    }
    for (const sta::RiseFall* rf : rfs) {
      const int idx = rf->index();
      data.arr[idx] = finiteTime(
          sta::delayAsFloat(
              dbsta->arrival(vertex, rf->asRiseFallBoth(), scenes, min_max)),
          kUnreached);
      data.slew[idx] = finiteTime(
          sta::delayAsFloat(
              dbsta->slew(vertex, rf->asRiseFallBoth(), scenes, min_max)),
          0.0f);
    }
    return true;
  };

  std::vector<InputData> data(n);
  for (size_t i = 0; i < n; ++i) {
    const sta::Pin* pin = network->findPin(drvr, cls[i]);
    if (pin == nullptr) {
      return nullptr;
    }
    const sta::Net* net = network->net(pin);
    if (net == nullptr || resizer_.dontTouch(net)
        || !measureInput(pin, data[i])) {
      return nullptr;
    }
  }

  // One term per constrained (output pin, output transition).
  struct ClassArc
  {
    size_t port_index;
    int in_rf;
    std::vector<float> delay;  // through this arc, for each input signal j
  };
  struct OutTerm
  {
    float required{0.0f};
    float arrival{0.0f};
    float fixed{kUnreached};  // max contribution of inputs outside the class
    std::vector<ClassArc> arcs;
    float identity_pred{kUnreached};
  };
  std::vector<OutTerm> terms;
  sta::ArcDelayCalc* arc_delay_calc = dbsta->arcDelayCalc();
  const sta::LoadPinIndexMap load_pin_index_map(network);
  std::map<const sta::LibertyPort*, InputData> side_inputs;

  sta::LibertyCellPortIterator port_iter(cell);
  while (port_iter.hasNext()) {
    sta::LibertyPort* out_port = port_iter.next();
    if (!out_port->direction()->isOutput()) {
      continue;
    }
    const sta::Pin* out_pin = network->findPin(drvr, out_port);
    if (out_pin == nullptr) {
      continue;
    }
    sta::Vertex* out_vertex = graph->pinDrvrVertex(out_pin);
    if (out_vertex == nullptr) {
      continue;
    }
    const float load_cap
        = dbsta->graphDelayCalc()->loadCap(out_pin, scene, min_max);
    std::array<OutTerm, 2> rf_terms;
    std::array<bool, 2> constrained{false, false};
    for (const sta::RiseFall* rf : rfs) {
      const int idx = rf->index();
      const float req = sta::delayAsFloat(
          dbsta->required(out_vertex, rf->asRiseFallBoth(), scenes, min_max));
      const float arr = sta::delayAsFloat(
          dbsta->arrival(out_vertex, rf->asRiseFallBoth(), scenes, min_max));
      constrained[idx] = std::isfinite(req) && std::fabs(req) < kTimeSentinel
                         && std::isfinite(arr)
                         && std::fabs(arr) < kTimeSentinel;
      rf_terms[idx].required = req;
      rf_terms[idx].arrival = arr;
    }
    if (!constrained[0] && !constrained[1]) {
      continue;
    }

    for (sta::TimingArcSet* arc_set : cell->timingArcSets()) {
      if (arc_set->to() != out_port || arc_set->role()->isTimingCheck()) {
        continue;
      }
      sta::LibertyPort* from = arc_set->from();
      if (from == nullptr || !from->direction()->isAnyInput()) {
        continue;
      }
      const auto cls_it = std::ranges::find(cls, from);
      const bool in_class = cls_it != cls.end();
      const InputData* side = nullptr;
      if (!in_class) {
        auto [it, inserted] = side_inputs.try_emplace(from);
        if (inserted) {
          const sta::Pin* side_pin = network->findPin(drvr, from);
          if (side_pin == nullptr || !measureInput(side_pin, it->second)) {
            it->second = InputData{};
          }
        }
        side = &it->second;
      }
      for (sta::TimingArc* arc : arc_set->arcs()) {
        const sta::RiseFall* in_rf = arc->fromEdge()->asRiseFall();
        const sta::RiseFall* out_rf = arc->toEdge()->asRiseFall();
        if (in_rf == nullptr || out_rf == nullptr
            || !constrained[out_rf->index()]) {
          continue;
        }
        OutTerm& term = rf_terms[out_rf->index()];
        const int in_idx = in_rf->index();
        auto arcDelay = [&](const float in_slew) {
          sta::ArcDcalcResult result
              = arc_delay_calc->gateDelay(nullptr,
                                          arc,
                                          in_slew,
                                          load_cap,
                                          nullptr,
                                          load_pin_index_map,
                                          scene,
                                          min_max);
          return sta::delayAsFloat(result.gateDelay());
        };
        if (in_class) {
          ClassArc class_arc{
              .port_index = static_cast<size_t>(cls_it - cls.begin()),
              .in_rf = in_idx,
              .delay = std::vector<float>(n, 0.0f)};
          for (size_t j = 0; j < n; ++j) {
            class_arc.delay[j] = arcDelay(data[j].slew[in_idx]);
          }
          term.arcs.push_back(std::move(class_arc));
        } else if (side->arr[in_idx] > kUnreached) {
          term.fixed = std::max(
              term.fixed, side->arr[in_idx] + arcDelay(side->slew[in_idx]));
        }
      }
    }
    for (const sta::RiseFall* rf : rfs) {
      const int idx = rf->index();
      if (constrained[idx] && !rf_terms[idx].arcs.empty()) {
        terms.push_back(std::move(rf_terms[idx]));
      }
    }
  }
  if (terms.empty()) {
    return nullptr;
  }

  // perm[i] = index of the input signal (net) placed on class pin i.
  auto predict = [&](const OutTerm& term, const std::vector<size_t>& perm) {
    float latest = term.fixed;
    for (const ClassArc& arc : term.arcs) {
      const size_t j = perm[arc.port_index];
      if (data[j].arr[arc.in_rf] > kUnreached) {
        latest = std::max(latest, data[j].arr[arc.in_rf] + arc.delay[j]);
      }
    }
    return latest;
  };
  std::vector<size_t> perm(n);
  for (size_t i = 0; i < n; ++i) {
    perm[i] = i;
  }
  for (OutTerm& term : terms) {
    term.identity_pred = predict(term, perm);
  }
  struct Score
  {
    float worst{std::numeric_limits<float>::infinity()};
    float tns{0.0f};
    bool valid{false};
  };
  auto score = [&](const std::vector<size_t>& p) {
    Score s;
    for (const OutTerm& term : terms) {
      if (term.identity_pred <= kUnreached) {
        continue;
      }
      // Measured slack shifted by the modelled arrival change.
      const float slack = term.required
                          - (term.arrival + predict(term, p)
                             - term.identity_pred);
      s.worst = std::min(s.worst, slack);
      s.tns += std::min(0.0f, slack);
      s.valid = true;
    }
    return s;
  };

  const Score identity = score(perm);
  if (!identity.valid) {
    return nullptr;
  }
  model_built = true;
  ++perm_cells_evaluated_;

  Score best = identity;
  std::vector<size_t> best_perm = perm;
  while (std::ranges::next_permutation(perm).found) {
    ++perm_assignments_scored_;
    const Score s = score(perm);
    if (s.worst < identity.worst) {
      continue;  // never trade the cell's worst output slack for TNS
    }
    const bool better
        = s.worst > best.worst + kSlackEps
          || (s.worst >= best.worst - kSlackEps && s.tns > best.tns + kSlackEps);
    if (better) {
      best = s;
      best_perm = perm;
    }
  }

  const float gain = (best.worst - identity.worst)
                     + kTnsWeight * (best.tns - identity.tns);
  bool is_identity = true;
  for (size_t i = 0; i < n; ++i) {
    is_identity = is_identity && best_perm[i] == i;
  }
  if (is_identity || gain <= 0.0f) {
    return nullptr;
  }

  // Decompose the assignment into journaled pairwise swaps.
  std::vector<SwapPinsCandidate::PortSwap> swaps;
  std::vector<size_t> cur(n);
  for (size_t i = 0; i < n; ++i) {
    cur[i] = i;
  }
  for (size_t i = 0; i < n; ++i) {
    if (cur[i] == best_perm[i]) {
      continue;
    }
    for (size_t k = i + 1; k < n; ++k) {
      if (cur[k] == best_perm[i]) {
        swaps.emplace_back(cls[i], cls[k]);
        std::swap(cur[i], cur[k]);
        break;
      }
    }
  }
  if (swaps.empty()) {
    return nullptr;
  }

  // The stock generator would swap only the critical input, onto the
  // fastest arc of the current output.
  ++perm_candidates_;
  if (swaps.size() > 1) {
    ++perm_multi_swap_candidates_;
  }
  const bool same_as_stock
      = stock_swap != nullptr && swaps.size() == 1
        && ((swaps[0].first == input_port && swaps[0].second == stock_swap)
            || (swaps[0].second == input_port
                && swaps[0].first == stock_swap));
  if (!same_as_stock) {
    ++perm_differs_from_stock_;
  }

  debugPrint(resizer_.logger(),
             RSZ,
             "swap_pins_move",
             2,
             "PERMUTE {}: {} swaps, worst {} -> {}, tns {} -> {}",
             network->pathName(drvr),
             swaps.size(),
             sta::delayAsString(
                 sta::Delay(identity.worst), 3, resizer_.staState()),
             sta::delayAsString(sta::Delay(best.worst), 3, resizer_.staState()),
             sta::delayAsString(
                 sta::Delay(identity.tns), 3, resizer_.staState()),
             sta::delayAsString(sta::Delay(best.tns), 3, resizer_.staState()));

  return std::make_unique<SwapPinsCandidate>(resizer_,
                                             target,
                                             drvr,
                                             drvr_port,
                                             std::move(swaps),
                                             std::move(cls),
                                             gain,
                                             &perm_records_);
}

bool SwapPinsGenerator::loadInputPort(const Target& target,
                                      sta::LibertyPort*& input_port) const
{
  const sta::Path* drvr_path = target.driverPath(resizer_);
  const sta::TimingArc* in_arc = drvr_path != nullptr
                                     ? drvr_path->prevArc(resizer_.staState())
                                     : nullptr;
  input_port = in_arc != nullptr ? in_arc->from() : nullptr;
  return input_port != nullptr && !input_port->direction()->isOutput();
}

bool SwapPinsGenerator::selectSwapPort(sta::Instance* drvr,
                                       sta::LibertyPort* drvr_port,
                                       sta::LibertyPort* input_port,
                                       const sta::Scene* scene,
                                       const sta::MinMax* min_max,
                                       const float load_cap,
                                       sta::LibertyPort*& swap_port,
                                       float& current_delay,
                                       float& swap_delay) const
{
  const LibertyPortVec& equiv_ports
      = equivPorts(drvr_port->libertyCell(), input_port);
  if (equiv_ports.empty()) {
    return false;
  }

  swap_port = input_port;
  sta::ArcDelay current_arc_delay = 0.0;
  sta::ArcDelay swap_arc_delay = 0.0;
  resizer_.annotateInputSlews(drvr, scene, min_max);
  resizer_.findSwapPinCandidate(input_port,
                                drvr_port,
                                equiv_ports,
                                load_cap,
                                scene,
                                min_max,
                                &swap_port,
                                &current_arc_delay,
                                &swap_arc_delay);
  resizer_.resetInputSlews();
  current_delay = current_arc_delay;
  swap_delay = swap_arc_delay;
  return swap_port != nullptr
         && !sta::LibertyPort::equiv(swap_port, input_port);
}

}  // namespace rsz
