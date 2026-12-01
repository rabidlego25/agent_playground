"""Properties of multi_hop's `split` knob (2026-11-29). Run: uv run tests/test_multi_hop_split.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.tasks import multi_hop  # noqa: E402


def facts(view: str) -> list[str]:
    return [ln[2:] for ln in view.splitlines() if ln.startswith("- ")]


for seed in range(9000, 9400):
    for depth in (2, 3, 4):
        full = multi_hop(seed, depth=depth)
        assert full.views is None and "split" not in full.difficulty
        for k in (2, 3):
            t = multi_hop(seed, depth=depth, split=k)
            assert t.answer == full.answer
            vs = [facts(v) for v in t.views]
            dealt = [f for v in vs for f in v]
            assert sorted(dealt) == sorted(facts(full.prompt)), "partition, no dupes, no loss"
            # gold path: start -> ... -> answer, `depth` hops; consecutive hops on different agents
            parent = dict(f.rstrip(".").split(" reports to ") for f in dealt)
            node, path = full.prompt.split("upward from ")[1].split(",")[0], []
            for _ in range(depth):
                f = f"{node} reports to {parent[node]}."
                path.append(next(i for i, v in enumerate(vs) if f in v))
                node = parent[node]
            assert node == t.answer
            assert all(a != b for a, b in zip(path, path[1:])), (seed, depth, k, path)
print("split knob: partition, gold invariance, alternating ownership hold on 1,200 tasks x 2 splits")
