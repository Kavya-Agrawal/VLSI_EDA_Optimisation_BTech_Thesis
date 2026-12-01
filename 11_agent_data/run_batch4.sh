#!/bin/bash
# Batch 4: starts when batch 3 ends; saves the champion binary (held-out test) first, then 5 more iterations.
cd "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis"
export PATH="/opt/homebrew/bin:$HOME/.local/bin:$PATH"
while pgrep -f run_batch3.sh >/dev/null; do sleep 30; done
export AGENT_PROVIDERS_PLANNER=claude,codex,antigravity AGENT_PROVIDERS_CODER=claude,codex,antigravity
export AGENT_PROVIDERS_FIX=claude,codex,antigravity AGENT_PROVIDERS_EVALUATOR=claude,codex,antigravity
export CLAUDE_MAX_USD_PLANNER=1.50 CLAUDE_MAX_USD_CODER=4.00 CLAUDE_MAX_USD_FIX=1.50 CLAUDE_MAX_USD_EVALUATOR=0.60
export RSZ_CODER_MODEL=opus
git add 02_openroad_evolved 06_evolved_results 10_agent_knowledge 2>/dev/null; git commit -q -m "results: batch 3 (iterations 25-29)" 2>/dev/null
echo "=== held-out test champion $(date +%T)"; make test-champion 2>&1 | tail -10
echo "=== batch 4 $(date +%T)"; make evolve N=5 BUDGET_USD=60 TIER=A REPLICATES=1
git add 02_openroad_evolved 06_evolved_results 10_agent_knowledge 12_test_results 2>/dev/null; git commit -q -m "results: batch 4 (iterations 30-34)" 2>/dev/null
echo "=== done $(date +%T)"
