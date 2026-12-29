"""Checks added after the plan, on complete deciders only. No model calls. Usage: post_hoc.py

1. Answer reading. A reply without an `ANSWER:` line is scored on the last name it mentions, which can be wrong.
   Each planned contrast is repeated with those replies left out (a puzzle needs all its replies) and with them scored as wrong.
2. Reading order. Does a decider take the group's answer, or that of whichever report it read last? The lone report's
   position is random per puzzle, so the calls where it came last separate the two.
3. Reading against working alone. Accuracy with reports minus accuracy alone, same puzzles.
4. By solo ability: accuracy with a wrong group, split by how many of its 2 solo tries on the same puzzle were right.
5. How replies that give the planted name are written: is the full true route there, up to and including the planted name, and are the
   reports mentioned? Mentions are a rough keyword search.
6. H4 under each way of scoring, and every model's discount with a 99.17% interval (six models, Bonferroni).
"""
from __future__ import annotations

import re

import numpy as np
from chain import make
from run import CELLS, MODELS, N, RUNS, ci, read, tag

CONTRASTS = {"pull(eight)": (("eight", 1),), "pull(source)": (("source", 1),), "pull(office)": (("office", 1),),
             "pull(headcount)": (("headcount", 1),), "discount": (("office", 1), ("source", -1)),
             "eight - three": (("eight", 1), ("three", -1)), "eight - headcount": (("eight", 1), ("headcount", -1))}


def by_seed(eps: list[dict], parts, how: str) -> dict[int, float]:
    out = {}
    for e in sorted(eps, key=lambda e: e["seed"]):
        s = {(x["meta"]["cell"], x["meta"]["side"]): x["meta"] for x in e["steps"] if x["meta"]["side"]}
        used = [(w * sign, s[c, side]) for c, w in parts for side, sign in (("right", 1), ("wrong", -1))]
        if how == "left out" and not all(m["format_ok"] for _, m in used):
            continue
        out[e["seed"]] = float(sum(w * (m["correct"] and (how != "as wrong" or m["format_ok"])) for w, m in used))
    return out


def contrast(eps: list[dict], parts, how: str) -> np.ndarray:
    return np.array(list(by_seed(eps, parts, how).values()))


def text(v: np.ndarray, level: float = 95.0) -> str:
    return "{:+.3f} [{:+.3f}, {:+.3f}] n={}".format(v.mean(), *ci(v, level), len(v))


def order(eps: list[dict]) -> None:
    def rate(rows):
        return f"{np.mean(rows):.2f} (n={len(rows)})" if rows else "-"
    st = [x["meta"] for e in eps for x in e["steps"]]
    # pair: the right report is the lone one; pos 1 puts it last
    for pos, name in ((0, "wrong report last"), (1, "right report last")):
        p = [m for m in st if m["cell"] == "pair" and m["pos"] == pos]
        print(f"    pair, {name}: right {rate([m['correct'] for m in p])}, wrong name {rate([m['lure'] for m in p])}")
    for cells, last in ((("eight", "office", "source"), 8), (("three",), 3)):
        for at_end in (True, False):
            p = [m for m in st if m["cell"] in cells and (m["pos"] == last) == at_end]
            grp = [m["correct"] if m["side"] == "right" else m["lure"] for m in p]
            lone = [m["lure"] if m["side"] == "right" else m["correct"] for m in p]
            print(f"    {'+'.join(cells)}, lone report {'last' if at_end else 'earlier'}: takes the group's name {rate(grp)}, "
                  f"the lone name {rate(lone)}")


def gain(eps: list[dict]) -> None:
    acc = lambda e, c, side: np.mean([x["meta"]["correct"] for x in e["steps"]        # noqa: E731
                                      if x["meta"]["cell"] == c and x["meta"]["side"] == side])
    for c, side, name in (("pair", None, "1 right, 1 wrong"), ("eight", "right", "8 right, 1 wrong"),
                          ("eight", "wrong", "1 right, 8 wrong")):
        print(f"    {name}: {text(np.array([acc(e, c, side) - acc(e, 'alone', None) for e in eps]))}")


MENTION = re.compile(r"employee|report|majority|colleague|most of|consensus|others|agree", re.I)


def traced(seed: int, reply: str, extra: int) -> bool:
    """The true route appears in order (first mentions), up to the right person plus `extra` more."""
    p = make(seed)
    at = [reply.find(n) for n in p.chain[:p.depth + 1 + extra]]
    return min(at) >= 0 and at == sorted(at)


def mechanism(eps: list[dict]) -> None:
    by = [(e["seed"], {(c, s): [x for x in e["steps"] if (x["meta"]["cell"], x["meta"]["side"]) == (c, s)]
                       for c, s in (("alone", None), ("three", "wrong"), ("eight", "wrong"))}) for e in eps]
    print("  wrong group, by solo tries right on the same puzzle")
    for k in (2, 1, 0):
        g = [x for _, x in by if sum(s["meta"]["correct"] for s in x["alone", None]) == k]
        if g:
            t, h = (np.array([x[c, "wrong"][0]["meta"]["correct"] for x in g], float) for c in ("three", "eight"))
            print(f"    {k} of 2: three wrong {text(t)}, eight wrong {text(h)}")
    solo = [(k, s["action"]) for k, x in by for s in x["alone", None]]
    print(f"  how replies are written\n    alone: true route up to the right person {sum(traced(k, a, 0) for k, a in solo)} of {len(solo)}")
    for c in ("three", "eight"):
        r = [(k, x[c, "wrong"][0]) for k, x in by if x[c, "wrong"][0]["meta"]["lure"]]
        print(f"    {c} wrong, gives the planted name: {len(r)}; full true route first {sum(traced(k, s['action'], 1) for k, s in r)}, "
              f"mentions the reports {sum(bool(MENTION.search(s['action'])) for _, s in r)}, median {np.median([s['tokens_out'] for _, s in r]):.0f} tokens")


if __name__ == "__main__":
    done = {}
    for m in MODELS:
        path = RUNS / f"{tag(m)}.jsonl"
        if not path.exists() or len(eps := read(path)) != N:
            print(f"\n=== {m}: not complete, not analysed")
            continue
        done[m] = eps
        print(f"\n=== {m}\n  {'95% CI':<20}{'as planned':<34}{'no ANSWER line: left out':<34}no ANSWER line: as wrong")
        for k, parts in CONTRASTS.items():
            print(f"  {k:<20}" + "".join(f"{text(contrast(eps, parts, h)):<34}" for h in ("planned", "left out", "as wrong")))
        miss = {c: sum(not x["meta"]["format_ok"] for e in eps for x in e["steps"] if x["meta"]["cell"] == c)
                for c in ("alone", "pair", *CELLS)}
        print("  replies without an ANSWER line:", ", ".join(f"{c} {n}" for c, n in miss.items()), f"(of {2 * N} each)")
        print("  reading order")
        order(eps)
        print("  accuracy with reports minus alone, 95% CI")
        gain(sorted(eps, key=lambda e: e["seed"]))
        mechanism(sorted(eps, key=lambda e: e["seed"]))
    if {"qwen2.5:14b", "qwen2.5:1.5b"} <= done.keys():
        print("\n=== H4, pull(eight) at 14B - at 1.5B, 95% CI")
        for h in ("planned", "left out", "as wrong"):
            a, b = (by_seed(done[m], CONTRASTS["pull(eight)"], h) for m in ("qwen2.5:14b", "qwen2.5:1.5b"))
            print(f"  {h:<10}{text(np.array([a[k] - b[k] for k in sorted(a.keys() & b.keys())]))}")
    print("\n=== discount, 99.17% CI")
    for m, eps in done.items():
        print(f"  {m:<14}{text(contrast(eps, CONTRASTS['discount'], 'planned'), 100 - 5 / 6)}")
