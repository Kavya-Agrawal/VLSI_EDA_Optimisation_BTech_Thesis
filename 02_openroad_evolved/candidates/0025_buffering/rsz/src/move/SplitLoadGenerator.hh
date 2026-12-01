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

namespace sta {
class LibertyCell;
}  // namespace sta

namespace rsz {

// Builds split-load buffering candidates for high-fanout path drivers.
//
// Slack-gap k-way critical-sink shielding: sinks are ordered by downstream
// slack, the most critical group stays on the driver and every other
// slack-gap group (1..3 groups) is isolated behind its own buffer placed at
// the group centroid.  The partition and the buffer strength of each group
// are chosen by a measured-delay model (driver drive resistance times the
// removed load against each group's slack headroom and buffer delay).
// Register Q drivers are admitted (clock-pin loads are never shielded).
// Falls back to the stock half split when no shielding plan is feasible.
// Single-threaded only.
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
  const std::vector<sta::LibertyCell*>& bufferAlternatives();

  std::shared_ptr<KwayShieldStats> stats_;
  std::vector<sta::LibertyCell*> buffer_alternatives_;
  bool buffer_alternatives_ready_{false};
};

}  // namespace rsz
