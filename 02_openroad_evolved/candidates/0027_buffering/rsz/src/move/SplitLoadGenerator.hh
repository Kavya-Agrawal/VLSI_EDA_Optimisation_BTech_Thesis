// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026-2026, The OpenROAD Authors

#pragma once

#include <memory>
#include <vector>

#include "MoveCandidate.hh"
#include "MoveGenerator.hh"
#include "OptimizerTypes.hh"
#include "SplitLoadCandidate.hh"
#include "rsz/Resizer.hh"

namespace rsz {

// Builds split-load buffering candidates for high-fanout path drivers.
// Partitions loads by timing criticality and produces one
// SplitLoadCandidate that places a buffer to isolate the non-critical
// subset from the driver.
//
// Equi-critical drivers (sink-slack spread below a fraction of the driver
// stage delay) have no tolerant subset to isolate; for them the generator
// instead emits a balanced geometric fanout-tree decomposition: the sinks are
// partitioned into k = ceil(sqrt(fanout)) spatial clusters of equal size and
// each cluster is driven by its own buffer.  Single-threaded only.
class SplitLoadGenerator : public MoveGenerator
{
 public:
  // === Construction =========================================================
  explicit SplitLoadGenerator(const GeneratorContext& context);
  ~SplitLoadGenerator() override;

  // === MoveGenerator API ====================================================
  MoveType type() const override { return MoveType::kSplitLoad; }
  std::vector<std::unique_ptr<MoveCandidate>> generate(
      const Target& target) override;

 private:
  void reportDecompStats() const;

  std::unique_ptr<FanoutDecompStats> decomp_stats_;
};

}  // namespace rsz
