"""018 -- which gold-free check lets a local answer skip the frontier model? Zero model calls.

Usage:  uv run --with numpy experiments/018-local-acceptance/run.py
"""
from __future__ import annotations

import re
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from lib.tasks import multi_hop                               # noqa: E402
from lib.trace import read                                    # noqa: E402

EXP = ROOT / "experiments"
EDGE = re.compile(r"([A-Z][a-z]+) reports to ([A-Z][a-z]+)")          # 013's, unchanged
QUESTION = re.compile(r"upward from ([A-Z][a-z]+), who is (\d+) levels? above")
B = 10_000


class Draw:
    """One stored sample: its answer, whether it is right, two code checks, tokens."""

    def __init__(self, step: dict, seed: int, difficulty: dict):
        t = multi_hop(seed, **difficulty)
        facts = set(EDGE.findall(t.prompt.split("\n\nFollowing")[0]))
        x, hops = QUESTION.search(t.prompt).groups()
        cited = EDGE.findall(step["action"])
        self.a = step["meta"]["parsed"] or ""
        self.ok = self.a.lower() == t.answer.lower()
        up = dict(cited)
        for _ in range(int(hops)):
            x = up.get(x)
        self.walk = bool(self.a) and x == self.a
        self.cite = bool(cited) and all(e in facts for e in cited)
        self.tok = step["tokens_in"] + step["tokens_out"]


def load(*files: str) -> dict[int, list[Draw]]:
    out: dict[int, list[Draw]] = {}
    for f in files:
        for e in read(EXP / f):
            out.setdefault(e["seed"], []).extend(
                Draw(s, e["seed"], e["config"]["difficulty"]) for s in e["steps"])
    return out


def same(ds) -> bool:
    return bool(ds[0].a) and all(d.a.lower() == ds[0].a.lower() for d in ds)


def ratio(rows: np.ndarray, seed: int = 18):
    """rows[task] = (accepted, accepted and right). -> precision, CI, coverage, CI."""
    idx = np.random.default_rng(seed).integers(0, len(rows), (B, len(rows)))
    s = rows[idx].sum(1)
    pr = s[:, 1] / np.maximum(s[:, 0], 1e-9)
    return (rows[:, 1].sum() / max(rows[:, 0].sum(), 1e-9), np.percentile(pr, [2.5, 97.5]),
            rows[:, 0].mean(), np.percentile(s[:, 0] / len(rows), [2.5, 97.5]), pr)


def rule(q: dict, k: int, test, others=()) -> np.ndarray:
    """Average over every k-subset of qwen samples; `others` are single-sample models."""
    out = []
    for s, ds in q.items():
        ext = [o[s][0] for o in others]
        v = [(test(list(c) + ext), test(list(c) + ext) and c[0].ok) for c in combinations(ds, k)]
        out.append(np.mean(v, 0))
    return np.array(out, float)


def line(name: str, calls: str, rows: np.ndarray):
    p, pc, c, cc, _ = ratio(rows)
    hit = "  MEETS TARGET" if p >= .95 and c >= .40 else ""
    print(f"  {name:44s} {calls:>5s}   {p:.3f} [{pc[0]:.3f}, {pc[1]:.3f}]   "
          f"{c:.3f} [{cc[0]:.3f}, {cc[1]:.3f}]   {c * (1 - p):.3f}{hit}")


def paired(name: str, a: np.ndarray, b: np.ndarray):
    d = ratio(a)[4] - ratio(b)[4]                             # same seed, so same resamples
    print(f"  {name}: precision difference {ratio(a)[0] - ratio(b)[0]:+.3f} "
          f"[{np.percentile(d, 2.5):+.3f}, {np.percentile(d, 97.5):+.3f}]")


HEAD = (f"  {'accept when':44s} {'calls':>5s}   {'precision, 95% CI':22s} {'coverage, 95% CI':22s}"
        "   wrong answers let through, per question")


def main() -> None:
    q = load("004-prompt-ceiling/runs/004_samples.jsonl",
             "006-ensemble-asymptote/runs/006_samples_ext.jsonl")
    mi = load("005-panel-at-ceiling/runs/005_samples_mistral-7b.jsonl")
    ll = load("005-panel-at-ceiling/runs/005_samples_llama3.1.jsonl")
    held = load("013-consistency-filter/runs/013_samples_pinned.jsonl")
    acc = lambda d: np.mean([np.mean([x.ok for x in v]) for v in d.values()])   # noqa: E731
    print(f"tasks {len(q)}, solo: qwen2.5 {acc(q):.3f}, mistral {acc(mi):.3f}, llama3.1 {acc(ll):.3f}"
          f"; second set {len(held)} tasks, qwen2.5 {acc(held):.3f}")

    walk, cite = (lambda c: c[0].walk), (lambda c: c[0].cite)
    both = lambda c: c[0].walk and c[0].cite                  # noqa: E731
    walk2 = lambda c: same(c) and all(d.walk for d in c)      # noqa: E731
    walk_other = lambda c: same(c) and c[0].walk              # noqa: E731
    R = {"always": rule(q, 1, lambda c: True), "q2": rule(q, 2, same), "q3": rule(q, 3, same),
         "qm": rule(q, 1, same, [mi]), "ql": rule(q, 1, same, [ll]),
         "qml": rule(q, 1, same, [mi, ll]), "walk": rule(q, 1, walk), "cite": rule(q, 1, cite),
         "both": rule(q, 1, both), "walk2": rule(q, 2, walk2),
         "walkm": rule(q, 1, walk_other, [mi])}
    names = [("always", "always (one qwen2.5 sample)", "1"), ("q2", "2 qwen2.5 samples agree", "2"),
             ("q3", "3 qwen2.5 samples agree", "3"), ("qm", "qwen2.5 and mistral agree", "2"),
             ("ql", "qwen2.5 and llama3.1 agree", "2"), ("qml", "all three models agree", "3"),
             ("walk", "code: steps lead to the answer (walk)", "1"),
             ("cite", "code: every cited fact is real (cite)", "1"),
             ("both", "code: walk and cite", "1"), ("walk2", "2 samples agree, both pass walk", "2"),
             ("walkm", "qwen2.5 passes walk and mistral agrees", "2")]
    print(f"\nseeds 5000-5194\n{HEAD}")
    for k, n, c in names:
        line(n, c, R[k])
    print("\nH2, H3 (paired by task)")
    paired("mistral agrees - second qwen2.5 agrees", R["qm"], R["q2"])
    paired("llama3.1 agrees - second qwen2.5 agrees", R["ql"], R["q2"])
    paired("walk on 1 sample - 3 samples agree", R["walk"], R["q3"])

    print(f"\nseeds 9000-9079\n{HEAD}")
    H = {"always": rule(held, 1, lambda c: True), "q2": rule(held, 2, same),
         "q3": rule(held, 3, same), "walk": rule(held, 1, walk), "cite": rule(held, 1, cite),
         "both": rule(held, 1, both), "walk2": rule(held, 2, walk2)}
    for k, n, c in names:
        if k in H:
            line(n, c, H[k])
    paired("walk on 1 sample - 3 samples agree", H["walk"], H["q3"])

    print("\nH4: k identical qwen2.5 answers (exact average over all subsets)")
    print("   k  precision  coverage   if errors were independent")
    base = None
    for k in (1, 2, 3, 4, 5, 7, 10, 15):
        num = den = 0.0
        for ds in q.values():
            cnt: dict[str, list] = {}
            for d in ds:
                if d.a:
                    cnt.setdefault(d.a.lower(), [0, d.ok])[0] += 1
            tot = np.prod([(15 - i) / (i + 1) for i in range(k)])
            for m, ok in cnt.values():
                w = np.prod([(m - i) / (i + 1) for i in range(k)]) / tot if m >= k else 0.0
                den += w
                num += w * ok
        if k == 2:
            base = (num / den) / (1 - num / den) / (acc(q) / (1 - acc(q)))
        ind = "" if base is None else acc(q) / (1 - acc(q)) * base ** (k - 1)
        print(f"  {k:2d}    {num / den:.3f}      {den / len(q):.3f}      "
              + ("" if ind == "" else f"{ind / (1 + ind):.3f}"))
    stuck = [s for s, ds in q.items() if not max(
        {d.a.lower(): (sum(e.a.lower() == d.a.lower() for e in ds), d.ok) for d in ds}.values())[1]]
    print(f"  tasks where the most common of 15 answers is wrong: {len(stuck)} of {len(q)}")
    ws = [d for s in stuck for d in q[s] if not d.ok]
    print(f"  on those tasks, walk rejects {np.mean([not d.walk for d in ws]):.3f} of wrong samples "
          f"(n={len(ws)}); on all other tasks "
          f"{np.mean([not d.walk for s in q if s not in stuck for d in q[s] if not d.ok]):.3f}")

    print("\nblind spots: wrong qwen2.5 samples by which check catches them")
    for tag, data in (("5000s", q), ("9000s", held)):
        w = [d for v in data.values() for d in v if not d.ok]
        g = [d for v in data.values() for d in v if d.ok]
        n = lambda f: sum(map(f, w)) / len(w)                 # noqa: E731
        print(f"  {tag}: n={len(w)}  walk only {n(lambda d: not d.walk and d.cite):.3f}  "
              f"cite only {n(lambda d: d.walk and not d.cite):.3f}  "
              f"both {n(lambda d: not d.walk and not d.cite):.3f}  "
              f"neither {n(lambda d: d.walk and d.cite):.3f}   right samples rejected: walk "
              f"{np.mean([not d.walk for d in g]):.3f}, cite {np.mean([not d.cite for d in g]):.3f}")

    print("\npost hoc: 95% interval on H4 at k=5, and what one agreeing answer is worth")
    five = np.array([[np.mean([same(c) for c in cs]), np.mean([same(c) and c[0].ok for c in cs])]
                     for cs in (list(combinations(ds, 5)) for ds in q.values())])
    p5, c5, *_ = ratio(five)
    print(f"  5 agree: {p5:.3f} [{c5[0]:.3f}, {c5[1]:.3f}]")
    odds = lambda r: ratio(r)[0] / (1 - ratio(r)[0])          # noqa: E731
    for n, k in (("second qwen2.5", "q2"), ("mistral", "qm"), ("llama3.1", "ql"), ("walk", "walk")):
        print(f"  {n:15s} multiplies the odds of being right by {odds(R[k]) / odds(R['always']):.2f}")

    print("\npost hoc: retry until a sample passes the check, up to k tries")
    print("  set    check       k   answered   precision   mean tries   right overall if the rest "
          "go unanswered")
    for tag, data, ks in (("5000s", q, (1, 2, 3, 5, 10, 15)), ("9000s", held, (1, 2, 3))):
        for name, f in (("walk", lambda d: d.walk), ("walk+cite", lambda d: d.walk and d.cite)):
            for k in ks:
                rng, res = np.random.default_rng(18), []
                for ds in data.values():
                    for _ in range(400):
                        o = [ds[i] for i in rng.permutation(len(ds))[:k]]
                        hit = next((i for i, d in enumerate(o) if f(d)), None)
                        res.append((hit is not None, hit is not None and o[hit].ok,
                                    k if hit is None else hit + 1))
                an, ok, tr = np.mean(res, 0)
                print(f"  {tag}  {name:10s} {k:2d}   {an:.3f}      {ok / an:.3f}       {tr:.2f}"
                      f"         {ok:.3f}")

    print("\nH5: five-sample vote with early stop (samples in stored order, three blocks of five)")
    used, match = [], []
    for ds in q.values():
        for b in range(0, 15, 5):
            cnt, order = {}, [d.a.lower() for d in ds[b:b + 5]]
            for i, a in enumerate(order, 1):
                cnt[a] = cnt.get(a, 0) + 1
                top = sorted(cnt.values(), reverse=True) + [0]
                if top[0] > top[1] + 5 - i:                   # nobody can catch the leader
                    break
            used.append(i)
            win = lambda c: max(c, key=c.get)                 # noqa: E731
            full = {a: order.count(a) for a in order}
            match.append(win(cnt) == win(full))
    print(f"  mean samples {np.mean(used):.2f} of 5, saved {1 - np.mean(used) / 5:.1%}; "
          f"same winner {sum(match)}/{len(match)}")
    t = np.mean([d.tok for v in q.values() for d in v])
    print(f"\ntokens per qwen2.5 sample {t:.0f}; mistral "
          f"{np.mean([v[0].tok for v in mi.values()]):.0f}; llama3.1 "
          f"{np.mean([v[0].tok for v in ll.values()]):.0f}")


if __name__ == "__main__":
    main()
