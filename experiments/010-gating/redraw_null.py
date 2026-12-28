"""010 correction 2 (2026-12-28) -- is "revision" distinguishable from a fresh redraw?

PEER_TEMPLATE (001, reused by 003/004/005/008/009) shows a revising agent the question and its
peers' answers, never its own round-one answer. So the split "already right loses 0.267,
already wrong gains 0.492" has a null that 010 never computed: regression to the mean. Here
each revision is compared with that task's stored draws 3..6, which are independent of the
three round-one answers (draws 0..2) and saw no peers.

Zero model calls. Usage:  uv run --with numpy experiments/010-gating/redraw_null.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from lib.tasks import multi_hop                               # noqa: E402
from lib.trace import read                                    # noqa: E402

EXP = ROOT / "experiments"
SETS = {"001": ("001-deliberation/runs/001_deliberate.jsonl",
                "001-deliberation/runs/001_samples.jsonl"),
        "004": ("004-prompt-ceiling/runs/004_deliberate.jsonl",
                "004-prompt-ceiling/runs/004_samples.jsonl")}
B = 10_000
COLS = ["n_right", "rev_right", "fresh_right", "n_wrong", "rev_wrong", "fresh_wrong",
        "gate_rev", "gate_fresh", "n", "chg_rev", "chg_fresh"]
STATS = {
    "already right: after peers": lambda s: s["rev_right"] / s["n_right"] - 1,
    "already right: fresh redraw": lambda s: s["fresh_right"] / s["n_right"] - 1,
    "already right: difference": lambda s: (s["rev_right"] - s["fresh_right"]) / s["n_right"],
    "already wrong: after peers": lambda s: s["rev_wrong"] / s["n_wrong"],
    "already wrong: fresh redraw": lambda s: s["fresh_wrong"] / s["n_wrong"],
    "already wrong: difference": lambda s: (s["rev_wrong"] - s["fresh_wrong"]) / s["n_wrong"],
    "all: after peers - fresh": lambda s: (s["rev_right"] + s["rev_wrong"] - s["fresh_right"]
                                           - s["fresh_wrong"]) / s["n"],
    "gate (all peers disagree), revise": lambda s: s["gate_rev"] / s["n"],
    "gate (all peers disagree), redraw": lambda s: s["gate_fresh"] / s["n"],
    "gate: revise - redraw": lambda s: (s["gate_rev"] - s["gate_fresh"]) / s["n"],
    "answer changed after peers": lambda s: s["chg_rev"] / s["n"],
    "answer changed by redraw": lambda s: s["chg_fresh"] / s["n"],
}


def low(x) -> str:
    return (x or "").lower()


def rows(delib: str, samples: str) -> np.ndarray:
    """One row of sums per task; tasks are the resampling unit."""
    draws = {e["seed"]: [low(s["meta"]["parsed"]) for s in e["steps"]]
             for e in read(EXP / samples)}
    out = []
    for e in read(EXP / delib):
        gold = low(multi_hop(e["seed"], **e["config"]["difficulty"]).answer)
        st = sorted(e["steps"], key=lambda s: s["meta"]["agent"])
        r1 = [low(s["meta"]["round1_parsed"]) for s in st]
        if r1 != draws[e["seed"]][:3]:
            raise ValueError(f"round one is not draws 0..2 for seed {e['seed']}")
        later = draws[e["seed"]][3:]
        fresh = float(np.mean([a == gold for a in later]))
        r = dict.fromkeys(COLS, 0.0)
        for i, s in enumerate(st):
            was, now = r1[i] == gold, low(s["meta"]["parsed"]) == gold
            side = "right" if was else "wrong"
            r[f"n_{side}"] += 1
            r[f"rev_{side}"] += now
            r[f"fresh_{side}"] += fresh
            if all(p != r1[i] for j, p in enumerate(r1) if j != i):
                r["gate_rev"] += now - was
                r["gate_fresh"] += fresh - was
            r["n"] += 1
            r["chg_rev"] += low(s["meta"]["parsed"]) != r1[i]
            r["chg_fresh"] += float(np.mean([a != r1[i] for a in later]))
        out.append([r[c] for c in COLS])
    return np.array(out)


def main() -> None:
    rng = np.random.default_rng(20261228)
    data = {k: rows(*v) for k, v in SETS.items()}
    data["pooled"] = np.vstack(list(data.values()))
    for tag, x in data.items():
        print(f"[{tag}] {len(x)} task records, {int(x[:, COLS.index('n')].sum())} instances")
        n = len(x)
        sums = np.array([x[rng.integers(0, n, n)].sum(0) for _ in range(B)])
        for name, f in STATS.items():
            est = f(dict(zip(COLS, x.sum(0))))
            lo, hi = np.percentile(f(dict(zip(COLS, sums.T))), [2.5, 97.5])
            print(f"  {name:36s} {est:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        print()


if __name__ == "__main__":
    main()
