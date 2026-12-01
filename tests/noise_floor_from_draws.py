"""Run-to-run noise floor, rebuilt 2026-11-29 from post-fix draws already on disk.

Replaces the 0.050 from probe_variance_floor.jsonl, which is pre-shortcut-fix (no `above`
key; depth 3; n=60) and was a single max-gap between two runs, not a standard error.

Each stored draw index j over the same 195 tasks is one independent "run" of a single-call
condition. The spread of per-run accuracy across draw indices is the run-to-run SD at n=195;
the SD of the gap between two runs is what an A/B on the same tasks must clear. Zero calls.

Usage:  uv run tests/noise_floor_from_draws.py
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETS = {
    "B1n prompt (004_samples 7 + 006_samples_ext 8 = 15 draws)": [
        ROOT / "experiments/004-prompt-ceiling/runs/004_samples.jsonl",
        ROOT / "experiments/006-ensemble-asymptote/runs/006_samples_ext.jsonl"],
    "bare prompt (001_samples)": [ROOT / "experiments/001-deliberation/runs/001_samples.jsonl"],
}


def draws(paths: list[Path]) -> dict[int, list[bool]]:
    by_task: dict[int, list[bool]] = {}
    for p in paths:
        for line in p.open():
            e = json.loads(line)
            if "above" not in e["config"].get("difficulty", {}):
                sys.exit(f"{p}: pre-fix record, refusing")
            by_task.setdefault(e["seed"], []).extend(bool(s["meta"]["correct"]) for s in e["steps"])
    return by_task


def main() -> None:
    rng = random.Random(20261129)
    for label, paths in SETS.items():
        bt = draws(paths)
        k = min(len(v) for v in bt.values())
        n = len(bt)
        runs = [sum(v[j] for v in bt.values()) / n for j in range(k)]
        sd = st.stdev(runs)
        gaps = [abs(a - b) for i, a in enumerate(runs) for b in runs[i + 1:]]
        # Binomial-within-task prediction: Var(run acc) = mean_t p_t(1-p_t) / n
        pt = [sum(v[:k]) / k for v in bt.values()]
        sd_pred = (sum(p * (1 - p) for p in pt) / n / n) ** 0.5
        # Task-set SE (what a fresh task sample adds): bootstrap tasks over the mean draw
        boot = sorted(st.mean(rng.choice(pt) for _ in range(n)) for _ in range(5000))
        print(f"== {label}: n={n} tasks, k={k} runs")
        print(f"   per-run acc: mean {st.mean(runs):.3f}, min {min(runs):.3f}, max {max(runs):.3f}")
        print(f"   run-to-run SD (empirical) {sd:.4f}   (binomial-within-task prediction {sd_pred:.4f})")
        print(f"   SD of a same-task A/B gap  {sd * 2 ** 0.5:.4f}  -> 2-sigma detectable gap {2 * sd * 2 ** 0.5:.3f}")
        print(f"   largest pairwise gap over {len(gaps)} pairs: {max(gaps):.3f}; median {st.median(gaps):.3f}")
        print(f"   task-set 95% interval on accuracy: [{boot[125]:.3f}, {boot[4875]:.3f}]"
              f" (half-width {(boot[4875] - boot[125]) / 2:.3f})\n")


if __name__ == "__main__":
    main()
