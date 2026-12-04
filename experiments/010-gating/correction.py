"""010 correction (2026-11-29) -- the gate table re-scored against true gold.

run.py read gold from e["outcome"], which on a deliberate record is the panel's
post-deliberation vote. This recomputes the README's hand-built gate table against gold
regenerated from the seed, per experiment, with a task-level bootstrap CI (the three agents
of a task share it, so tasks -- not instances -- are the resampling unit). It also adds the
comparison the original omitted: a free round-one majority vote.

Zero model calls. Usage:  uv run experiments/010-gating/correction.py
"""
from __future__ import annotations

import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from lib.tasks import multi_hop                               # noqa: E402
from lib.trace import read                                    # noqa: E402

NATURAL = {
    "001": ROOT / "experiments/001-deliberation/runs/001_deliberate.jsonl",
    "004": ROOT / "experiments/004-prompt-ceiling/runs/004_deliberate.jsonl",
}
B = 10_000


def tasks(path: Path, gold_from_outcome: bool) -> list[dict]:
    """Per task: per-agent accuracy under each policy (each a mean over the 3 agents)."""
    out = []
    for e in read(path):
        gold = ((e.get("outcome") or "") if gold_from_outcome
                else multi_hop(e["seed"], **e["config"]["difficulty"]).answer).lower()
        st = sorted(e["steps"], key=lambda s: s["meta"]["agent"])
        r1 = [(s["meta"]["round1_parsed"] or "").lower() for s in st]
        rv = [(s["meta"]["parsed"] or "").lower() for s in st]
        c = Counter(r1)
        top = max(c.values())
        vote = next(a for a in r1 if c[a] == top)      # earliest-agent tiebreak
        row = Counter()
        for i in range(len(st)):
            peers = [r1[j] for j in range(len(st)) if j != i]
            all_dis = all(p != r1[i] for p in peers)
            any_dis = any(p != r1[i] for p in peers)
            unan = len(set(peers)) == 1
            row["never"] += r1[i] == gold
            row["always"] += rv[i] == gold
            row["peers unanimous"] += (rv[i] if unan else r1[i]) == gold
            row["any peer disagrees"] += (rv[i] if any_dis else r1[i]) == gold
            row["every peer disagrees"] += (rv[i] if all_dis else r1[i]) == gold
            row["round-one vote (free)"] += vote == gold
            row["_fires"] += all_dis
        out.append({k: v / len(st) for k, v in row.items()})
    return out


def ci(xs: list[float], rng: random.Random) -> tuple[float, float]:
    n = len(xs)
    ms = sorted(sum(xs[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return ms[int(0.025 * B)], ms[int(0.975 * B)]


def main() -> None:
    rng = random.Random(20261129)
    pols = ["always", "peers unanimous", "any peer disagrees", "every peer disagrees",
            "round-one vote (free)"]
    for label, flag in (("CORRECTED (gold from seed)", False),):
        print(f"== {label}")
        data = {k: tasks(p, flag) for k, p in NATURAL.items()}
        data["pooled"] = data["001"] + data["004"]
        for tag, ts in data.items():
            n = len(ts)
            fires = sum(t["_fires"] for t in ts) / n
            print(f"  [{tag}] n={n} tasks, every-peer-disagrees fires {fires:.2f}")
            print(f"    {'policy':24s} {'value vs never':>15s} {'95% CI':>18s}"
                  f" {'vs always':>10s} {'95% CI':>18s}")
            for p in pols:
                d = [t[p] - t["never"] for t in ts]
                da = [t[p] - t["always"] for t in ts]
                lo, hi = ci(d, rng)
                alo, ahi = ci(da, rng)
                print(f"    {p:24s} {sum(d)/n:+15.3f} [{lo:+.3f}, {hi:+.3f}]"
                      f" {sum(da)/n:+10.3f} [{alo:+.3f}, {ahi:+.3f}]")
            g = [t["every peer disagrees"] - t["round-one vote (free)"] for t in ts]
            lo, hi = ci(g, rng)
            print(f"    gate minus free vote: {sum(g)/n:+.3f} [{lo:+.3f}, {hi:+.3f}]\n")


if __name__ == "__main__":
    main()
