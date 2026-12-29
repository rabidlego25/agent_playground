"""017b post hoc (2026-12-29, not pre-registered): where does the frozen one-step rule miss?

Usage: uv run --with numpy experiments/017-swarm-dynamics/posthoc_b.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from run import FROZEN, RUNS, boot, draws, predict, solo_logit   # noqa: E402

F, d = json.loads(FROZEN.read_text()), draws()
S = [json.loads(x) for x in (RUNS / "017b.jsonl").read_text().splitlines()]
seeds = F["seeds"]
rows = []
for e in S:
    c, prev = e["config"], {}
    for s in sorted(e["steps"], key=lambda s: s["meta"]["round"]):
        m = s["meta"]
        a = prev.get(m["round"] - 1, {})
        # answers read exist in the trace only from round 2 on; round 1 reads stored draws
        rd = [a[i] for i in m["read"]] if m["round"] > 1 else [None, None]
        prev.setdefault(m["round"], {})[m["agent"]] = (m["parsed"] or "").lower()
        rows.append(dict(t=e["seed"], arm=c["arm"], start=c["start"], r=m["round"], own=m["own"],
                         n=m["n_right"], ok=m["correct"], fmt=m["format_ok"], rd=rd,
                         ans=(m["parsed"] or "").lower()))
for arm in ("hidden", "self"):
    R = [x for x in rows if x["arm"] == arm]
    p = predict(arm, F["arms"][arm]["coef"], solo_logit(d, [x["t"] for x in R]),
                np.array([x["n"] / 2 for x in R]), np.array([x["own"] for x in R]))
    for x, q in zip(R, p):
        x["e"] = x["ok"] - q
print("format misses", sum(not x["fmt"] for x in rows), "of", len(rows))


def by_task(sel, key="e"):
    v = [[x[key] for x in rows if x["t"] == t and sel(x)] for t in seeds]
    return np.array([np.mean(u) for u in v if u]), sum(map(len, v))


print("\nactual - predicted, given the number of right peers actually read (95% CI over tasks)")
for arm in ("hidden", "self"):
    for r in (1, 2, 3, 4):
        out = []
        for st in ("right", "wrong"):
            v, n = by_task(lambda x: x["arm"] == arm and x["r"] == r and x["start"] == st)
            out.append("%s start %+.3f [%+.3f, %+.3f]" % (st, *boot(v, .95)))
        print(f"  {arm:6s} round {r}: " + "   ".join(out))
    a = lambda st: np.array([np.mean([x["e"] for x in rows if x["t"] == t and x["arm"] == arm      # noqa: E731
                                      and x["r"] > 1 and x["start"] == st]) for t in seeds])
    print("  %-6s rounds 2-4, right start minus wrong start: %+.3f [%+.3f, %+.3f]"
          % (arm, *boot(a("right") - a("wrong"), .95)))

print("\nrounds 2-4, accuracy by what was read (pooled arms)")
for name, f in (("two right", lambda x: x["n"] == 2), ("one right", lambda x: x["n"] == 1),
                ("two wrong, same answer", lambda x: x["n"] == 0 and x["rd"][0] == x["rd"][1]),
                ("two wrong, different", lambda x: x["n"] == 0 and x["rd"][0] != x["rd"][1])):
    for st in ("right", "wrong"):
        u = [x for x in rows if x["r"] > 1 and x["start"] == st and f(x)]
        if u:
            print(f"  {name:24s} {st:5s} start  acc {np.mean([x['ok'] for x in u]):.3f}  "
                  f"actual-pred {np.mean([x['e'] for x in u]):+.3f}  n={len(u)}")

print("\nwrong start: share of wrong agents holding the most common wrong answer, by round")
for r in (1, 2, 3, 4):
    v = []
    for e in S:
        w = [x["ans"] for x in rows if x["t"] == e["seed"] and x["arm"] == e["config"]["arm"]
             and x["start"] == "wrong" and x["r"] == r and not x["ok"]]
        if e["config"]["start"] == "wrong" and len(w) > 1:
            v.append(max(Counter(w).values()) / len(w))
    print(f"  round {r}: {np.mean(v):.3f}  ({len(v)} swarms with 2+ wrong agents)")

print("\nfinal right agents out of 8, number of swarms")
for arm in ("hidden", "self"):
    for st in ("right", "wrong"):
        k = Counter(sum(x["ok"] for x in rows if x["t"] == t and x["arm"] == arm
                        and x["start"] == st and x["r"] == 4) for t in seeds)
        print(f"  {arm:6s} {st:5s} start: " + " ".join(f"{i}:{k[i]}" for i in range(9)))

print("\nslope: accuracy after two right peers minus after two wrong peers, within the same task")
for arm in ("hidden", "self"):
    for name, f in (("round 1", lambda x: x["r"] == 1), ("rounds 2-4", lambda x: x["r"] > 1)):
        v, pr = [], []
        for t in seeds:
            c = {n: [x for x in rows if x["t"] == t and x["arm"] == arm and f(x) and x["n"] == n]
                 for n in (0, 2)}
            if min(map(len, c.values())) >= 3:
                v.append(np.mean([x["ok"] for x in c[2]]) - np.mean([x["ok"] for x in c[0]]))
                pr.append(v[-1] - np.mean([x["ok"] - x["e"] for x in c[2]])
                          + np.mean([x["ok"] - x["e"] for x in c[0]]))
        print("  %-6s %-10s %+.3f [%+.3f, %+.3f]   minus rule %+.3f [%+.3f, %+.3f]   tasks %d"
              % (arm, name, *boot(np.array(v), .95), *boot(np.array(pr), .95), len(v)))

print("\nif each task keeps its own round-1 gap g, mean of g^4 against (mean g)^4")
for arm in ("hidden", "self"):
    acc = lambda t, st, r: np.mean([x["ok"] for x in rows if x["t"] == t and x["arm"] == arm    # noqa: E731
                                    and x["start"] == st and x["r"] == r])
    g = np.array([acc(t, "right", 1) - acc(t, "wrong", 1) for t in seeds])
    # subtract binomial noise from the variance: 8 agents per start
    var = np.mean([(acc(t, "right", 1) * (1 - acc(t, "right", 1))
                    + acc(t, "wrong", 1) * (1 - acc(t, "wrong", 1))) / 7 for t in seeds])
    sd = max(g.var(ddof=1) - var, 0) ** .5
    z = np.clip(np.random.default_rng(17).normal(g.mean(), sd, 200_000), -1, 1)
    print(f"  {arm:6s} mean g {g.mean():.3f}, between-task SD after removing noise {sd:.3f}: "
          f"(mean g)^4 {g.mean() ** 4:.3f}, mean of g^4 {np.mean(z ** 4):.3f}")
