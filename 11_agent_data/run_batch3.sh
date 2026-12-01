#!/bin/bash
# Batch 3: Claude for every role (user has credits), Opus coder, higher caps. Held-out test first.
cd "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis"
export PATH="/opt/homebrew/bin:$HOME/.local/bin:$PATH"
export AGENT_PROVIDERS_PLANNER=claude,codex,antigravity AGENT_PROVIDERS_CODER=claude,codex,antigravity
export AGENT_PROVIDERS_FIX=claude,codex,antigravity AGENT_PROVIDERS_EVALUATOR=claude,codex,antigravity
export CLAUDE_MAX_USD_PLANNER=1.50 CLAUDE_MAX_USD_CODER=4.00 CLAUDE_MAX_USD_FIX=1.50 CLAUDE_MAX_USD_EVALUATOR=0.60
export RSZ_CODER_MODEL=opus
echo "=== held-out test champion $(date +%T)"; make test-champion 2>&1 | tail -12
echo "=== batch 3 $(date +%T)"; make evolve N=5 BUDGET_USD=60 TIER=A REPLICATES=1
echo "=== done $(date +%T)"
