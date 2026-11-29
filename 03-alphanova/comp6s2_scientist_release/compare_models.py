import sys, subprocess
from pathlib import Path
SCRIPT_DIR = Path("D:/Projects/Quant/quant-competition-research/03-alphanova/comp6s2_scientist_release")
sys.path.insert(0, str(SCRIPT_DIR))
from research_harness import ResearchHarness
from submission_top10_novel import AlphaNovaTop10NovelPredictor

best_code = subprocess.check_output(
    ["git", "-C", "D:/Projects/Quant/quant-competition-research", "show", "e280651:03-alphanova/submission.py"],
    text=True
)
ns = {}
exec(best_code, ns)
BestPredictor = ns["AlphaSpreadPredictor"]

harness = ResearchHarness()
print("Evaluating Attempt 1 (Rank 370 on leaderboard)...")
res_best = harness.run_walkforward(BestPredictor, train_full=True, gauge_fix=False, verbose=False)
print("Evaluating Attempt 11...")
res_attempt11 = harness.run_walkforward(AlphaNovaTop10NovelPredictor, train_full=True, gauge_fix=False, verbose=False)

print("=" * 65)
print(f"{'METRIC':<25} | {'ATTEMPT 1 (Rank 370)':<18} | {'ATTEMPT 11 (Rank 571)':<18}")
print("-" * 65)
for k in ["net_sharpe", "gross_sharpe", "cost_drag", "mean_turnover", "win_rate_pct"]:
    v1 = res_best.get(k, 0)
    v2 = res_attempt11.get(k, 0)
    print(f"{k:<25} | {v1:<18.5f} | {v2:<18.5f}")
print("=" * 65)
