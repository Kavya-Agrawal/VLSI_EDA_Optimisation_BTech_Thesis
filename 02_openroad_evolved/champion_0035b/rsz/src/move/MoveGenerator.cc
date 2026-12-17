// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#include "MoveGenerator.hh"

#include <algorithm>
#include <cmath>
#include <functional>
#include <limits>
#include <map>
#include <memory>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

#include "db_sta/dbNetwork.hh"
#include "db_sta/dbSta.hh"
#include "odb/db.h"
#include "odb/geom.h"
#include "rsz/Resizer.hh"
#include "sta/Delay.hh"
#include "sta/FuncExpr.hh"
#include "sta/Graph.hh"
#include "sta/GraphDelayCalc.hh"
#include "sta/Liberty.hh"
#include "sta/LibertyClass.hh"
#include "sta/MinMax.hh"
#include "sta/Network.hh"
#include "sta/PortDirection.hh"
#include "sta/Scene.hh"
#include "sta/Transition.hh"
#include "utl/Logger.h"

namespace rsz {

const sta::LibertyPort* MoveGenerator::findScenePort(
    const sta::LibertyCell* cell,
    const std::string& port_name,
    const int lib_ap_index) const
{
  if (cell == nullptr) {
    return nullptr;
  }

  const sta::LibertyPort* port = cell->findLibertyPort(port_name);
  return port != nullptr ? port->scenePort(lib_ap_index) : nullptr;
}

bool MoveGenerator::weakerCellFirst(const sta::LibertyCell* lhs,
                                    const sta::LibertyCell* rhs,
                                    const std::string& drvr_port_name,
                                    const int lib_ap_index) const
{
  return weakerCellFirst(
      lhs, rhs, drvr_port_name, lib_ap_index, nullptr, sta::MinMax::max());
}

bool MoveGenerator::weakerCellFirst(const sta::LibertyCell* lhs,
                                    const sta::LibertyCell* rhs,
                                    const std::string& drvr_port_name,
                                    const int lib_ap_index,
                                    const sta::RiseFall* drvr_rf,
                                    const sta::MinMax* min_max) const
{
  const sta::LibertyPort* lhs_port
      = findScenePort(lhs, drvr_port_name, lib_ap_index);
  const sta::LibertyPort* rhs_port
      = findScenePort(rhs, drvr_port_name, lib_ap_index);
  if ((lhs_port != nullptr) != (rhs_port != nullptr)) {
    return lhs_port != nullptr;
  }
  if (lhs_port == nullptr) {
    return lhs->name() < rhs->name();
  }

  const float lhs_drive_resistance
      = lhs_port->driveResistance(drvr_rf, min_max);
  const float rhs_drive_resistance
      = rhs_port->driveResistance(drvr_rf, min_max);
  const float lhs_max_drive_resistance = lhs_port->driveResistance();
  const float rhs_max_drive_resistance = rhs_port->driveResistance();
  const sta::ArcDelay lhs_intrinsic
      = lhs_port->intrinsicDelay(drvr_rf, min_max, resizer_.staState());
  const sta::ArcDelay rhs_intrinsic
      = rhs_port->intrinsicDelay(drvr_rf, min_max, resizer_.staState());
  return std::tie(lhs_drive_resistance, lhs_max_drive_resistance, lhs_intrinsic)
         > std::tie(
             rhs_drive_resistance, rhs_max_drive_resistance, rhs_intrinsic);
}

namespace {

constexpr size_t kCutMaxLeaves = 4;
constexpr size_t kMaxCoversPerTarget = 4;

using PortValue = std::function<bool(const sta::LibertyPort*)>;

bool evalExpr(const sta::FuncExpr* expr, const PortValue& value)
{
  using Op = sta::FuncExpr::Op;
  switch (expr->op()) {
    case Op::port:
      return value(expr->port());
    case Op::not_:
      return !evalExpr(expr->left(), value);
    case Op::or_:
      return evalExpr(expr->left(), value) || evalExpr(expr->right(), value);
    case Op::and_:
      return evalExpr(expr->left(), value) && evalExpr(expr->right(), value);
    case Op::xor_:
      return evalExpr(expr->left(), value) != evalExpr(expr->right(), value);
    case Op::one:
      return true;
    case Op::zero:
      return false;
  }
  return false;
}

std::vector<const sta::LibertyPort*> sortedSupport(const sta::FuncExpr* expr)
{
  std::vector<const sta::LibertyPort*> ports;
  for (const sta::LibertyPort* port : expr->ports()) {
    ports.push_back(port);
  }
  std::ranges::sort(ports,
                    [](const sta::LibertyPort* a, const sta::LibertyPort* b) {
                      return a->name() < b->name();
                    });
  return ports;
}

// The single functional output of a combinational cell, or nullptr when the
// cell has several outputs or a non-input/output signal port.
sta::LibertyPort* singleOutput(sta::LibertyCell* cell,
                               std::vector<sta::LibertyPort*>* inputs)
{
  sta::LibertyPort* output = nullptr;
  sta::LibertyCellPortIterator port_iter(cell);
  while (port_iter.hasNext()) {
    sta::LibertyPort* port = port_iter.next();
    if (port->hasMembers() || port->tristateEnable() != nullptr) {
      return nullptr;
    }
    const sta::PortDirection* dir = port->direction();
    if (dir->isPowerGround()) {
      continue;
    }
    if (dir->isInput()) {
      if (inputs != nullptr) {
        inputs->push_back(port);
      }
    } else if (dir->isOutput() && output == nullptr
               && port->function() != nullptr) {
      output = port;
    } else {
      return nullptr;
    }
  }
  return output;
}

class CutCoverCandidate : public MoveCandidate
{
 public:
  // input_map: (cover gate input port, pin whose net is the leaf) pairs.
  // inv_cell: optional output inverter (nullptr for a direct cover).
  CutCoverCandidate(
      Resizer& resizer,
      const Target& target,
      sta::Pin* drvr_pin,
      sta::Instance* drvr_inst,
      sta::Instance* parent,
      sta::LibertyCell* cover_cell,
      sta::LibertyCell* inv_cell,
      const odb::Point& loc,
      std::vector<std::pair<sta::LibertyPort*, sta::Pin*>> input_map,
      std::vector<sta::Pin*> moved_loads);

  MoveResult apply() override;
  std::string key() const;
  std::vector<std::string> neighbours() const;
  MoveType type() const override { return MoveType::kSizeUp; }

 private:
  bool connectInputs();
  sta::Pin* firstPin(sta::Instance* inst, bool output) const;
  void moveLoads(odb::dbITerm* out_iterm, sta::Net* out_net);

  sta::Pin* drvr_pin_{nullptr};
  sta::Instance* drvr_inst_{nullptr};
  sta::Instance* parent_{nullptr};
  sta::LibertyCell* cover_cell_{nullptr};
  sta::LibertyCell* inv_cell_{nullptr};
  odb::Point loc_;
  std::vector<std::pair<sta::LibertyPort*, sta::Pin*>> input_map_;
  std::vector<sta::Pin*> moved_loads_;
  sta::Instance* cover_inst_{nullptr};
  sta::Instance* inv_inst_{nullptr};
};

CutCoverCandidate::CutCoverCandidate(
    Resizer& resizer,
    const Target& target,
    sta::Pin* drvr_pin,
    sta::Instance* drvr_inst,
    sta::Instance* parent,
    sta::LibertyCell* cover_cell,
    sta::LibertyCell* inv_cell,
    const odb::Point& loc,
    std::vector<std::pair<sta::LibertyPort*, sta::Pin*>> input_map,
    std::vector<sta::Pin*> moved_loads)
    : MoveCandidate(resizer, target),
      drvr_pin_(drvr_pin),
      drvr_inst_(drvr_inst),
      parent_(parent),
      cover_cell_(cover_cell),
      inv_cell_(inv_cell),
      loc_(loc),
      input_map_(std::move(input_map)),
      moved_loads_(std::move(moved_loads))
{
}

sta::Pin* CutCoverCandidate::firstPin(sta::Instance* inst,
                                      const bool output) const
{
  std::unique_ptr<sta::InstancePinIterator> pin_iter{
      resizer_.network()->pinIterator(inst)};
  while (pin_iter->hasNext()) {
    sta::Pin* pin = pin_iter->next();
    const sta::PortDirection* dir = resizer_.network()->direction(pin);
    if (output ? dir->isOutput() : dir->isInput()) {
      return pin;
    }
  }
  return nullptr;
}

bool CutCoverCandidate::connectInputs()
{
  // Each cover input joins the net (flat and hierarchical) of the cut leaf
  // that carries the matched Boolean variable.
  for (const auto& [cover_port, leaf_pin] : input_map_) {
    odb::dbNet* dbnet = resizer_.dbNetwork()->flatNet(leaf_pin);
    if (dbnet == nullptr) {
      return false;
    }
    resizer_.sta()->connectPin(
        cover_inst_, cover_port, resizer_.dbNetwork()->dbToSta(dbnet));
    odb::dbModNet* modnet = resizer_.dbNetwork()->hierNet(leaf_pin);
    if (modnet != nullptr) {
      sta::Pin* cover_pin
          = resizer_.dbNetwork()->findPin(cover_inst_, cover_port->name());
      odb::dbITerm* iterm = cover_pin != nullptr
                                ? resizer_.dbNetwork()->flatPin(cover_pin)
                                : nullptr;
      if (iterm != nullptr) {
        iterm->connect(modnet);
      }
    }
  }
  return true;
}

void CutCoverCandidate::moveLoads(odb::dbITerm* out_iterm, sta::Net* out_net)
{
  for (sta::Pin* load_pin : moved_loads_) {
    odb::dbITerm* load_iterm = resizer_.dbNetwork()->flatPin(load_pin);
    sta::Port* load_port = resizer_.network()->port(load_pin);
    sta::Instance* load = resizer_.network()->instance(load_pin);
    sta::Instance* load_parent
        = resizer_.dbNetwork()->getOwningInstanceParent(load_pin);
    resizer_.sta()->disconnectPin(load_pin);
    if (load_parent != parent_) {
      resizer_.dbNetwork()->hierarchicalConnect(out_iterm, load_iterm);
    } else {
      resizer_.sta()->connectPin(load, load_port, out_net);
    }
  }
}

MoveResult CutCoverCandidate::apply()
{
  cover_inst_ = resizer_.makeInstance(cover_cell_, "cutcover", parent_, loc_);
  if (cover_inst_ == nullptr || !connectInputs()) {
    return rejectedMove();
  }
  sta::Pin* cover_out = firstPin(cover_inst_, true);
  if (cover_out == nullptr) {
    return rejectedMove();
  }
  sta::Net* cover_net = resizer_.dbNetwork()->makeNet(parent_);
  resizer_.sta()->connectPin(
      cover_inst_, resizer_.network()->port(cover_out), cover_net);
  sta::Pin* final_out = cover_out;
  sta::Net* final_net = cover_net;
  if (inv_cell_ != nullptr) {
    // NPN output negation: the gate computes the complement and the inverter
    // restores the polarity while driving the moved loads.
    inv_inst_ = resizer_.makeInstance(inv_cell_, "cutcover", parent_, loc_);
    if (inv_inst_ == nullptr) {
      return rejectedMove();
    }
    sta::Pin* inv_in = firstPin(inv_inst_, false);
    sta::Pin* inv_out = firstPin(inv_inst_, true);
    if (inv_in == nullptr || inv_out == nullptr) {
      return rejectedMove();
    }
    resizer_.sta()->connectPin(
        inv_inst_, resizer_.network()->port(inv_in), cover_net);
    final_net = resizer_.dbNetwork()->makeNet(parent_);
    resizer_.sta()->connectPin(
        inv_inst_, resizer_.network()->port(inv_out), final_net);
    final_out = inv_out;
  }
  odb::dbITerm* out_iterm = resizer_.dbNetwork()->flatPin(final_out);
  if (out_iterm == nullptr) {
    return rejectedMove();
  }
  moveLoads(out_iterm, final_net);
  for (const auto& [port, leaf] : input_map_) {
    (void) port;
    resizer_.invalidateParasitics(resizer_.network()->net(leaf));
  }
  resizer_.invalidateParasitics(resizer_.network()->net(drvr_pin_));
  resizer_.invalidateParasitics(cover_net);
  resizer_.invalidateParasitics(final_net);

  debugPrint(resizer_.logger(),
             utl::RSZ,
             "size_up_move",
             1,
             "ACCEPT CutCover {}: {} loads -> {} ({}{})",
             resizer_.network()->pathName(drvr_pin_),
             moved_loads_.size(),
             resizer_.network()->pathName(cover_inst_),
             cover_cell_->name(),
             inv_cell_ != nullptr ? "+INV" : "");
  MoveResult result{
      .accepted = true,
      .type = MoveType::kSizeUp,
      .move_count = 1,
      .touched_instances = {cover_inst_, drvr_inst_},
  };
  if (inv_inst_ != nullptr) {
    result.touched_instances.push_back(inv_inst_);
  }
  return result;
}

std::string CutCoverCandidate::key() const
{
  auto* network = resizer_.network();
  std::string signature = network->pathName(drvr_pin_);
  signature += ":" + network->libertyCell(drvr_inst_)->name();
  signature += ":" + cover_cell_->libertyLibrary()->name();
  signature += ":" + cover_cell_->name();
  signature += inv_cell_ != nullptr ? ":" + inv_cell_->name() : ":direct";
  for (const auto& [port, leaf] : input_map_) {
    signature += ":" + port->name() + "=" + network->pathName(leaf);
    if (auto* drivers = network->drivers(network->net(leaf));
        drivers != nullptr && drivers->size() == 1) {
      const auto* driver = *drivers->begin();
      if (const auto* cell = network->libertyCell(network->instance(driver));
          cell != nullptr) {
        signature += ":" + cell->name();
      }
    }
  }
  return signature;
}

std::vector<std::string> CutCoverCandidate::neighbours() const
{
  auto* network = resizer_.network();
  std::vector<std::string> pins;
  auto add_outputs = [&](sta::Instance* inst) {
    if (inst == nullptr || !network->isLeaf(inst)) {
      return;
    }
    std::unique_ptr<sta::InstancePinIterator> iter(network->pinIterator(inst));
    while (iter->hasNext()) {
      const sta::Pin* pin = iter->next();
      if (network->direction(pin)->isOutput() && network->net(pin) != nullptr) {
        pins.emplace_back(network->pathName(pin));
      }
    }
  };
  add_outputs(cover_inst_);
  add_outputs(inv_inst_);
  for (const auto& [port, leaf] : input_map_) {
    (void) port;
    auto* drivers = network->drivers(network->net(leaf));
    if (drivers != nullptr && drivers->size() == 1) {
      add_outputs(network->instance(*drivers->begin()));
    }
  }
  for (const sta::Pin* load : moved_loads_) {
    add_outputs(network->instance(load));
  }
  std::ranges::sort(pins);
  pins.erase(std::unique(pins.begin(), pins.end()), pins.end());
  return pins;
}

}  // namespace

LogicPortfolioGenerator::LogicPortfolioGenerator(
    const GeneratorContext& context,
    const bool cuts_enabled,
    LogicPortfolioStats& stats,
    std::function<bool()> stop)
    : MoveGenerator(context),
      cuts_enabled_(cuts_enabled),
      stats_(stats),
      stop_(std::move(stop))
{
}

std::vector<std::unique_ptr<MoveCandidate>> LogicPortfolioGenerator::generate(
    const Target& target)
{
  ++stats_.examined;
  sta::Pin* pin = target.driver_pin;
  if (stop_() || pin == nullptr || resizer_.network()->isTopLevelPort(pin)) {
    return {};
  }
  sta::Instance* inst = resizer_.network()->instance(pin);
  sta::LibertyPort* port = resizer_.network()->libertyPort(pin);
  if (inst == nullptr || !resizer_.network()->isLeaf(inst) || port == nullptr
      || port->function() == nullptr || resizer_.dontTouch(pin)
      || resizer_.dontTouch(inst) || resizer_.isFixed(inst)
      || !resizer_.isLogicStdCell(inst)
      || !port->libertyCell()->sequentials().empty()
      || port->tristateEnable() != nullptr
      || port->libertyCell()->isIsolationCell()
      || port->libertyCell()->isLevelShifter()
      || resizer_.dontTouch(resizer_.network()->net(pin))) {
    return {};
  }
  // Arm A re-implements a combinational output. Arm B additionally absorbs
  // fanins and matches complemented functions plus a driving inverter.
  const sta::Scene* scene = target.activeScene(resizer_);
  const sta::MinMax* min_max = target.minMax(resizer_);
  if (scene == nullptr || min_max == nullptr) {
    return {};
  }
  const float cap
      = resizer_.sta()->graphDelayCalc()->loadCap(pin, scene, min_max);
  return makeCutCovers(target, pin, inst, port, cap, scene, min_max);
}

std::string LogicPortfolioGenerator::key(const MoveCandidate& candidate)
{
  return static_cast<const CutCoverCandidate&>(candidate).key();
}

std::vector<std::string> LogicPortfolioGenerator::neighbours(
    const MoveCandidate& candidate)
{
  return static_cast<const CutCoverCandidate&>(candidate).neighbours();
}

void LogicPortfolioGenerator::buildCoverLibrary()
{
  if (cover_library_built_) {
    return;
  }
  cover_library_built_ = true;

  std::vector<sta::LibertyCell*> cells;
  std::unique_ptr<sta::LibertyLibraryIterator> lib_iter(
      resizer_.network()->libertyLibraryIterator());
  while (lib_iter->hasNext()) {
    sta::LibertyLibrary* lib = lib_iter->next();
    sta::LibertyCellIterator cell_iter(lib);
    while (cell_iter.hasNext()) {
      cells.push_back(cell_iter.next());
    }
  }
  std::ranges::stable_sort(cells, [](sta::LibertyCell* a, sta::LibertyCell* b) {
    return std::tie(a->libertyLibrary()->name(), a->name())
           < std::tie(b->libertyLibrary()->name(), b->name());
  });

  for (sta::LibertyCell* cell : cells) {
    if (stop_()) {
      return;
    }
    if (!resizer_.isLinkCell(cell) || resizer_.dontUse(cell)
        || !cell->sequentials().empty() || cell->isIsolationCell()
        || cell->isLevelShifter() || cell->isMacro() || cell->isPad()
        || cell->isMemory() || resizer_.dbNetwork()->staToDb(cell) == nullptr) {
      continue;
    }
    std::vector<sta::LibertyPort*> inputs;
    sta::LibertyPort* output = singleOutput(cell, &inputs);
    const size_t k = inputs.size();
    if (output == nullptr || k < 1 || k > kCutMaxLeaves
        || output->function()->ports().size() != k) {
      continue;
    }
    std::ranges::sort(inputs,
                      [](const sta::LibertyPort* a, const sta::LibertyPort* b) {
                        return a->name() < b->name();
                      });
    // Every input assignment (P-equivalence class) of the gate.  Symmetric
    // gates yield several assignments for one table; all are kept so the
    // cover can route the latest leaf to the fastest pin.
    std::vector<int> perm(k);
    for (size_t i = 0; i < k; ++i) {
      perm[i] = static_cast<int>(i);
    }
    do {
      std::vector<sta::LibertyPort*> vars(k);
      for (size_t j = 0; j < k; ++j) {
        vars[perm[j]] = inputs[j];
      }
      unsigned table = 0;
      for (unsigned row = 0; row < (1U << k); ++row) {
        const PortValue value = [&](const sta::LibertyPort* port) {
          for (size_t i = 0; i < k; ++i) {
            if (vars[i] == port) {
              return ((row >> i) & 1U) != 0;
            }
          }
          return false;
        };
        if (evalExpr(output->function(), value)) {
          table |= 1U << row;
        }
      }
      if (k == 1) {
        if (table == 0x1U) {
          inverters_.push_back(cell);
        }
        break;
      }
      cover_library_[{static_cast<int>(k), table}].push_back(
          CoverMatch{.cell = cell, .output = output, .inputs = vars});
    } while (std::next_permutation(perm.begin(), perm.end()));
  }
}

std::vector<LogicPortfolioGenerator::Cut>
LogicPortfolioGenerator::enumerateCuts(sta::Instance* root,
                                       sta::LibertyPort* root_port,
                                       const float load_cap,
                                       const sta::Scene* scene,
                                       const sta::MinMax* min_max)
{
  std::vector<Cut> cuts;
  const sta::FuncExpr* root_func = root_port->function();
  if (root_func == nullptr) {
    return cuts;
  }
  const std::vector<const sta::LibertyPort*> root_vars
      = sortedSupport(root_func);
  if (root_vars.empty() || root_vars.size() > kCutMaxLeaves
      || std::ranges::any_of(root_vars, [](const sta::LibertyPort* port) {
           return port->hasMembers() || !port->direction()->isInput();
         })) {
    return cuts;
  }
  sta::Network* network = resizer_.network();
  sta::dbNetwork* db_network = resizer_.dbNetwork();
  sta::Graph* graph = resizer_.graph();
  const sta::MinMax* max_mode = resizer_.maxAnalysisMode();
  sta::Pin* root_out = network->findPin(root, root_port->name().c_str());
  sta::Instance* root_parent
      = root_out != nullptr ? db_network->getOwningInstanceParent(root_out)
                            : nullptr;

  // Per-pin arc delays of the root under its current load.
  sta::ArcDelay base_delay;
  std::map<sta::LibertyPort*, sta::ArcDelay> other_delays;
  resizer_.swapPinDelays(const_cast<sta::LibertyPort*>(root_vars[0]),
                         root_port,
                         load_cap,
                         scene,
                         min_max,
                         base_delay,
                         other_delays);
  auto root_delay = [&](const sta::LibertyPort* port) -> float {
    if (port == root_vars[0]) {
      return base_delay;
    }
    auto it = other_delays.find(const_cast<sta::LibertyPort*>(port));
    return it != other_delays.end() ? static_cast<float>(it->second) : 0.0f;
  };

  // A fan-in absorbable into the cut: single-output combinational driver in
  // the same module whose output feeds only this root pin.
  struct Fanin
  {
    sta::Pin* root_pin{nullptr};
    const sta::Net* net{nullptr};
    sta::Instance* inst{nullptr};
    sta::LibertyPort* port{nullptr};
    std::vector<const sta::LibertyPort*> vars;
    std::map<const sta::LibertyPort*, float> delays;
  };
  std::vector<Fanin> fanins(root_vars.size());
  for (size_t v = 0; v < root_vars.size(); ++v) {
    Fanin& fanin = fanins[v];
    fanin.root_pin = network->findPin(root, root_vars[v]->name().c_str());
    fanin.net
        = fanin.root_pin != nullptr ? network->net(fanin.root_pin) : nullptr;
    if (fanin.net == nullptr
        || db_network->flatNet(fanin.root_pin) == nullptr) {
      return cuts;
    }
    sta::PinSet* drivers = network->drivers(fanin.net);
    if (drivers == nullptr || drivers->size() != 1) {
      continue;
    }
    const sta::Pin* drvr = *drivers->begin();
    sta::Instance* drvr_inst = network->instance(drvr);
    sta::LibertyPort* drvr_port = network->libertyPort(drvr);
    if (drvr_inst == nullptr || !network->isLeaf(drvr_inst)
        || drvr_port == nullptr || network->isTopLevelPort(drvr)
        || !resizer_.isLogicStdCell(drvr_inst) || resizer_.dontTouch(drvr_inst)
        || resizer_.isFixed(drvr_inst) || resizer_.dontTouch(fanin.net)
        || resizer_.fanoutLoadCount(drvr) != 1
        || db_network->getOwningInstanceParent(const_cast<sta::Pin*>(drvr))
               != root_parent
        || singleOutput(drvr_port->libertyCell(), nullptr) != drvr_port
        || !drvr_port->libertyCell()->sequentials().empty()) {
      continue;
    }
    std::vector<const sta::LibertyPort*> vars
        = sortedSupport(drvr_port->function());
    if (vars.empty() || vars.size() > kCutMaxLeaves) {
      continue;
    }
    const float drvr_load
        = resizer_.sta()->graphDelayCalc()->loadCap(drvr, scene, min_max);
    sta::ArcDelay fanin_base;
    std::map<sta::LibertyPort*, sta::ArcDelay> fanin_other;
    resizer_.swapPinDelays(const_cast<sta::LibertyPort*>(vars[0]),
                           drvr_port,
                           drvr_load,
                           scene,
                           min_max,
                           fanin_base,
                           fanin_other);
    for (const sta::LibertyPort* var : vars) {
      float delay = 0.0f;
      if (var == vars[0]) {
        delay = fanin_base;
      } else {
        auto it = fanin_other.find(const_cast<sta::LibertyPort*>(var));
        if (it != fanin_other.end()) {
          delay = it->second;
        }
      }
      fanin.delays[var] = delay;
    }
    fanin.inst = drvr_inst;
    fanin.port = drvr_port;
    fanin.vars = std::move(vars);
  }

  auto leaf_index = [](Cut& cut, sta::Pin* pin, const sta::Net* net) {
    for (size_t i = 0; i < cut.leaves.size(); ++i) {
      if (cut.leaves[i].net == net) {
        return static_cast<int>(i);
      }
    }
    cut.leaves.push_back(CutLeaf{.pin = pin, .net = net});
    return static_cast<int>(cut.leaves.size()) - 1;
  };

  const unsigned masks = cuts_enabled_ ? 1U << root_vars.size() : 1U;
  for (unsigned mask = 0; mask < masks; ++mask) {
    if (stop_()) {
      return {};
    }
    Cut cut;
    bool ok = true;
    // For each root variable: its leaf index, or -1 if absorbed.
    std::vector<int> root_leaf(root_vars.size(), -1);
    // For absorbed variables: fan-in variable -> leaf index.
    std::vector<std::vector<int>> fanin_leaf(root_vars.size());
    std::vector<float> leaf_delay;
    for (size_t v = 0; v < root_vars.size() && ok; ++v) {
      const Fanin& fanin = fanins[v];
      if ((mask >> v) & 1U) {
        if (fanin.inst == nullptr) {
          ok = false;
          break;
        }
        ++cut.absorbed_count;
        if (cut.absorbed == nullptr) {
          cut.absorbed = fanin.port->libertyCell();
        }
        for (const sta::LibertyPort* var : fanin.vars) {
          sta::Pin* pin = network->findPin(fanin.inst, var->name().c_str());
          const sta::Net* net = pin != nullptr ? network->net(pin) : nullptr;
          if (net == nullptr || db_network->flatNet(pin) == nullptr) {
            ok = false;
            break;
          }
          const int idx = leaf_index(cut, pin, net);
          leaf_delay.resize(cut.leaves.size(), 0.0f);
          leaf_delay[idx] = std::max(
              leaf_delay[idx], fanin.delays.at(var) + root_delay(root_vars[v]));
          fanin_leaf[v].push_back(idx);
        }
      } else {
        const int idx = leaf_index(cut, fanin.root_pin, fanin.net);
        leaf_delay.resize(cut.leaves.size(), 0.0f);
        leaf_delay[idx] = std::max(leaf_delay[idx], root_delay(root_vars[v]));
        root_leaf[v] = idx;
      }
    }
    const size_t k = cut.leaves.size();
    if (!ok || k < 2 || k > kCutMaxLeaves) {
      continue;
    }

    // Truth table of the cut function over its leaves.
    for (unsigned row = 0; row < (1U << k); ++row) {
      auto bit = [row](const int idx) { return ((row >> idx) & 1U) != 0; };
      const PortValue root_value = [&](const sta::LibertyPort* port) {
        for (size_t v = 0; v < root_vars.size(); ++v) {
          if (root_vars[v] != port) {
            continue;
          }
          if (root_leaf[v] >= 0) {
            return bit(root_leaf[v]);
          }
          const Fanin& fanin = fanins[v];
          const PortValue fanin_value = [&](const sta::LibertyPort* fport) {
            for (size_t f = 0; f < fanin.vars.size(); ++f) {
              if (fanin.vars[f] == fport) {
                return bit(fanin_leaf[v][f]);
              }
            }
            return false;
          };
          return evalExpr(fanin.port->function(), fanin_value);
        }
        return false;
      };
      if (evalExpr(root_func, root_value)) {
        cut.table |= 1U << row;
      }
    }

    // Leaf timing: current slack at the cut pin, the delay from the leaf
    // through the existing cut, and the leaf driver's resistance.
    for (size_t i = 0; i < k; ++i) {
      CutLeaf& leaf = cut.leaves[i];
      leaf.old_delay = leaf_delay[i];
      sta::Vertex* vertex = graph->pinLoadVertex(leaf.pin);
      leaf.slack
          = vertex != nullptr
                ? static_cast<float>(resizer_.sta()->slack(vertex, max_mode))
                : std::numeric_limits<float>::max();
      sta::PinSet* drivers = network->drivers(leaf.net);
      leaf.drive_r = (drivers != nullptr && drivers->size() == 1)
                         ? resizer_.driveResistance(*drivers->begin())
                         : 0.0f;
    }
    if (cut.absorbed_count > 0) {
      ++stats_.absorbed_cuts;
    }
    ++stats_.cuts;
    cuts.push_back(std::move(cut));
  }
  return cuts;
}

std::vector<std::unique_ptr<MoveCandidate>>
LogicPortfolioGenerator::makeCutCovers(const Target& target,
                                       sta::Pin* drvr_pin,
                                       sta::Instance* inst,
                                       sta::LibertyPort* drvr_port,
                                       const float load_cap,
                                       const sta::Scene* scene,
                                       const sta::MinMax* min_max)
{
  std::vector<std::unique_ptr<MoveCandidate>> candidates;
  if (scene == nullptr || min_max == nullptr) {
    return candidates;
  }
  LogicPortfolioStats& stats = stats_;
  buildCoverLibrary();

  sta::Network* network = resizer_.network();
  sta::dbNetwork* db_network = resizer_.dbNetwork();
  sta::Instance* parent = db_network->getOwningInstanceParent(drvr_pin);
  sta::Vertex* drvr_vertex = resizer_.graph()->pinDrvrVertex(drvr_pin);
  if (parent == nullptr || drvr_vertex == nullptr) {
    return candidates;
  }

  // Every movable load of the root output moves to the cover output.
  std::vector<sta::Pin*> moved_loads;
  sta::VertexOutEdgeIterator edge_iter(drvr_vertex, resizer_.graph());
  while (edge_iter.hasNext()) {
    sta::Edge* edge = edge_iter.next();
    sta::Pin* load_pin = edge->to(resizer_.graph())->pin();
    if (load_pin == nullptr || network->isTopLevelPort(load_pin)
        || !network->isLeaf(network->instance(load_pin))
        || resizer_.dontTouch(load_pin)
        || resizer_.dontTouch(network->instance(load_pin))) {
      continue;
    }
    appendUnique(moved_loads, load_pin);
  }
  if (moved_loads.empty()) {
    return candidates;
  }
  std::ranges::sort(moved_loads,
                    [network](const sta::Pin* a, const sta::Pin* b) {
                      return network->pathNameLess(a, b);
                    });

  // Root output slew under its load: the cover must not drive it slower.
  sta::ArcDelay root_delays[sta::RiseFall::index_count];
  sta::Slew root_slews[sta::RiseFall::index_count];
  resizer_.gateDelays(
      drvr_port, load_cap, scene, min_max, root_delays, root_slews);
  const float root_slew = std::max(static_cast<float>(root_slews[0]),
                                   static_cast<float>(root_slews[1]));

  auto slew_ok = [&](sta::LibertyPort* out, const float cap) {
    float cap_limit = 0.0f;
    bool cap_exists = false;
    out->capacitanceLimit(min_max, cap_limit, cap_exists);
    if (cap_exists && cap > cap_limit) {
      return false;
    }
    sta::ArcDelay delays[sta::RiseFall::index_count];
    sta::Slew slews[sta::RiseFall::index_count];
    resizer_.gateDelays(out, cap, scene, min_max, delays, slews);
    const float slew
        = std::max(static_cast<float>(slews[0]), static_cast<float>(slews[1]));
    float slew_limit = 0.0f;
    bool slew_exists = false;
    out->slewLimit(min_max, slew_limit, slew_exists);
    if (slew_exists && slew > slew_limit) {
      return false;
    }
    return slew <= root_slew || (slew_exists && slew <= 0.8f * slew_limit);
  };

  sta::LibertyCell* root_cell = drvr_port->libertyCell();
  const sta::LibertyCellSeq root_family = resizer_.getSwappableCells(root_cell);
  auto in_root_family = [&](sta::LibertyCell* cell) {
    return cell == root_cell
           || std::ranges::find(root_family, cell) != root_family.end();
  };

  struct Option
  {
    float gain{0.0f};
    const Cut* cut{nullptr};
    const CoverMatch* match{nullptr};
    sta::LibertyCell* inv{nullptr};
  };
  std::vector<Option> options;
  bool any_match = false;
  bool drv_limited = false;

  const std::vector<Cut> cuts
      = enumerateCuts(inst, drvr_port, load_cap, scene, min_max);
  for (const Cut& cut : cuts) {
    // Connectivity restrictions remain hard even for the compound arm.
    if (std::ranges::any_of(cut.leaves, [&](const CutLeaf& leaf) {
          return resizer_.dontTouch(leaf.pin) || resizer_.dontTouch(leaf.net);
        })) {
      ++stats.filtered;
      continue;
    }
    const int k = static_cast<int>(cut.leaves.size());
    const unsigned mask = (1U << (1U << k)) - 1U;
    float old_slack = std::numeric_limits<float>::max();
    for (const CutLeaf& leaf : cut.leaves) {
      old_slack = std::min(old_slack, leaf.slack);
    }
    // Direct covers (table) and output-negated covers (~table + inverter).
    for (const bool negate : {false, true}) {
      if (negate && !cuts_enabled_) {
        continue;
      }
      const unsigned table = negate ? (~cut.table & mask) : cut.table;
      auto lib_it = cover_library_.find({k, table});
      if (lib_it == cover_library_.end()) {
        continue;
      }
      std::vector<sta::LibertyCell*> invs;
      if (negate) {
        invs = inverters_;
      } else {
        invs.push_back(nullptr);
      }
      for (const CoverMatch& match : lib_it->second) {
        if (stop_()) {
          return {};
        }
        if (!negate && cut.absorbed_count == 0 && in_root_family(match.cell)) {
          continue;  // plain resizing of the root: stock sizing's domain
        }
        ++stats.matched;
        any_match = true;
        for (sta::LibertyCell* inv : invs) {
          if (stop_()) {
            return {};
          }
          sta::LibertyPort* inv_out = nullptr;
          float inv_delay = 0.0f;
          float gate_load = load_cap;
          if (inv != nullptr) {
            std::vector<sta::LibertyPort*> inv_in;
            inv_out = singleOutput(inv, &inv_in);
            if (inv_out == nullptr || inv_in.size() != 1) {
              continue;
            }
            gate_load = inv_in[0]->capacitance();
            inv_delay = resizer_.gateDelay(inv_out, load_cap, scene, min_max);
          }
          // Electrical guards (DRV first).
          bool drv_ok
              = slew_ok(inv != nullptr ? inv_out : match.output, load_cap);
          for (int i = 0; i < k && drv_ok; ++i) {
            const CutLeaf& leaf = cut.leaves[i];
            if (resizer_.dontTouch(leaf.net)) {
              drv_ok = false;
              break;
            }
            sta::PinSet* drivers = network->drivers(leaf.net);
            if (drivers == nullptr || drivers->size() != 1) {
              drv_ok = false;
              break;
            }
            const sta::Pin* leaf_drvr = *drivers->begin();
            float fanout = 0.0f;
            float max_fanout = 0.0f;
            float fanout_slack = 0.0f;
            if (!resizer_.checkMaxCapOK(leaf_drvr,
                                        match.inputs[i]->capacitance())
                || (!resizer_.checkFanout(leaf_drvr,
                                          scene->mode(),
                                          resizer_.maxAnalysisMode(),
                                          fanout,
                                          max_fanout,
                                          fanout_slack)
                    && fanout_slack < 1.0f)
                || resizer_.fanoutLoadCount(leaf_drvr) + 1
                       > Resizer::kDefaultMaxFanout) {
              drv_ok = false;
            }
          }
          if (!drv_ok && !compensation_) {
            drv_limited = true;
            ++stats.filtered;
            continue;
          }
          if (!drv_ok) {
            // Neighbour upsizing can repair the predicted electrical cost;
            // full STA still enforces all DRV guards on the compound journal.
            ++stats.compensation_admitted;
          }
          // Arrival-aware estimate: the new worst slack over the leaves when
          // each leaf goes through its assigned cover pin, minus the extra
          // input load on its driver.  The latest leaf therefore prefers the
          // fastest pin of a symmetric gate.
          sta::ArcDelay base;
          std::map<sta::LibertyPort*, sta::ArcDelay> other;
          resizer_.swapPinDelays(match.inputs[0],
                                 match.output,
                                 gate_load,
                                 scene,
                                 min_max,
                                 base,
                                 other);
          float new_slack = std::numeric_limits<float>::max();
          for (int i = 0; i < k; ++i) {
            const CutLeaf& leaf = cut.leaves[i];
            sta::LibertyPort* pin_port = match.inputs[i];
            float arc = base;
            if (i != 0) {
              auto it = other.find(pin_port);
              arc = it != other.end() ? static_cast<float>(it->second) : 0.0f;
            }
            const float new_delay = arc + inv_delay;
            const float penalty = leaf.drive_r * pin_port->capacitance();
            new_slack = std::min(
                new_slack, leaf.slack + leaf.old_delay - new_delay - penalty);
          }
          const float gain = new_slack - old_slack;
          if (!std::isfinite(gain)) {
            ++stats.filtered;
            continue;
          }
          // The load/arc model ranks alternatives; measured STA decides
          // acceptance. A nonpositive estimate is not a safety violation.
          options.push_back(
              Option{.gain = gain, .cut = &cut, .match = &match, .inv = inv});
        }
      }
    }
  }
  if (options.empty()) {
    if (drv_limited) {
      ++stats.rejected_drv;
    } else if (any_match) {
      ++stats.no_gain;
    }
    return candidates;
  }

  // Deterministic ranking: estimated gain, then cell names.
  std::ranges::stable_sort(options, [](const Option& a, const Option& b) {
    if (a.gain != b.gain) {
      return a.gain > b.gain;
    }
    const std::string an = a.inv != nullptr ? a.inv->name() : "";
    const std::string bn = b.inv != nullptr ? b.inv->name() : "";
    return std::tie(a.match->cell->name(), an)
           < std::tie(b.match->cell->name(), bn);
  });
  if (options.front().gain <= 0.0f) {
    ++stats.no_gain;
  }

  // Try a bounded set: the strongest estimate need not win measured STA.
  for (const Option& option : options) {
    if (candidates.size() >= kMaxCoversPerTarget) {
      break;
    }
    std::vector<std::pair<sta::LibertyPort*, sta::Pin*>> input_map;
    for (size_t i = 0; i < option.cut->leaves.size(); ++i) {
      input_map.emplace_back(option.match->inputs[i],
                             option.cut->leaves[i].pin);
    }
    ++stats.proposed;
    if (option.inv != nullptr) {
      ++stats.inverted;
    }
    candidates.push_back(
        std::make_unique<CutCoverCandidate>(resizer_,
                                            target,
                                            drvr_pin,
                                            inst,
                                            parent,
                                            option.match->cell,
                                            option.inv,
                                            db_network->location(drvr_pin),
                                            std::move(input_map),
                                            moved_loads));
  }
  return candidates;
}

}  // namespace rsz
