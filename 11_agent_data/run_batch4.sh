#!/bin/bash
# Batch 4: after batch 3 ends, switch evaluation to stock's strongest pipeline (LEGACY then PARALLEL_EVAL, high
# effort), re-baseline train + held-out test, re-measure the champion in that mode, then evolve 5 iterations.
set -u
cd "/Users/kavyaagrawal/Desktop/Github repos and Projects/VLSI_EDA_Optimisation_BTech_Thesis"
export PATH="/opt/homebrew/bin:$HOME/.local/bin:$PATH"
while pgrep -f run_batch3.sh >/dev/null; do sleep 30; done
git add 02_openroad_evolved 06_evolved_results 10_agent_knowledge 2>/dev/null; git commit -q -m "results: batch 3 (iterations 25-29)" 2>/dev/null
echo "=== held-out test (legacy mode) $(date +%T)"; make test-champion 2>&1 | tail -8
IT=$(python3 -c "import json;print(json.load(open('02_openroad_evolved/champion.json'))['iteration'])")
cp -r "12_test_results/champion_$(printf %04d $IT)" "12_test_results/champion_$(printf %04d $IT)_legacy_mode" 2>/dev/null
export RSZ_REPAIR_TIMING_ARGS='-setup -repair_tns 100 -phases "LEGACY PARALLEL_EVAL" -effort high'
echo "=== switch eval mode: $RSZ_REPAIR_TIMING_ARGS $(date +%T)"
cp 05_baseline_results/baseline.json 05_baseline_results/baseline_legacy_mode.json
cp 05_baseline_results/SUMMARY.md 05_baseline_results/SUMMARY_legacy_mode.md
cp 12_test_results/baseline.json 12_test_results/baseline_legacy_mode.json
cd 03_evolution_framework && .venv/bin/python -m rszevolve baseline --tier A --replicates 1 --variants stressed 2>&1 | tail -2
.venv/bin/python -m rszevolve rebase-champion --tier A 2>&1 | tail -1
.venv/bin/python -m rszevolve test --baseline-only 2>&1 | tail -1
cd ..
sed -i '' 's/^repair_timing -setup -repair_tns 100 -verbose$/repair_timing -setup -repair_tns 100 -phases "LEGACY PARALLEL_EVAL" -effort high/' 09_agent_context/EVAL_CONTRACT.md 2>/dev/null
make test-champion 2>&1 | tail -8
git add 05_baseline_results 12_test_results 02_openroad_evolved 06_evolved_results 09_agent_context 2>/dev/null; git commit -q -m "eval: switch loop and held-out test to LEGACY+PARALLEL_EVAL high-effort mode; re-baseline; rebase champion" 2>/dev/null
export AGENT_PROVIDERS_PLANNER=claude,codex,antigravity AGENT_PROVIDERS_CODER=claude,codex,antigravity
export AGENT_PROVIDERS_FIX=claude,codex,antigravity AGENT_PROVIDERS_EVALUATOR=claude,codex,antigravity
export CLAUDE_MAX_USD_PLANNER=1.50 CLAUDE_MAX_USD_CODER=4.00 CLAUDE_MAX_USD_FIX=1.50 CLAUDE_MAX_USD_EVALUATOR=0.60
export RSZ_CODER_MODEL=opus
echo "=== batch 4 $(date +%T)"; make evolve N=5 BUDGET_USD=60 TIER=A REPLICATES=1
git add 02_openroad_evolved 06_evolved_results 10_agent_knowledge 12_test_results 2>/dev/null; git commit -q -m "results: batch 4 (iterations 30-34)" 2>/dev/null
echo "=== done $(date +%T)"
