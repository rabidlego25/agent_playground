"""Tables for the 019 pilot (feasibility only)."""
import collections, json, re
from pathlib import Path
R = Path(__file__).parent / "runs"
rows = lambda w: [json.loads(l) for l in (R / f"pilot-{w}.jsonl").open()]
print("solo: right / lure / other / no answer, n")
c = collections.defaultdict(collections.Counter); t = collections.defaultdict(list)
for r in rows("solo") + (rows("check") if (R / "pilot-check.jsonl").exists() else []):
    k = (r["model"], r["puzzle"])
    c[k]["right" if r["correct"] else "lure" if r["answer"] == r["lure"] else "none" if not r["answer"] else "other"] += 1
    t[k].append((r["tokens_out"], r["latency_ms"] / 1000))
for k, v in c.items():
    n = sum(v.values()); print(*k, *(f"{x} {v[x]/n:.2f}" for x in ("right", "lure", "other", "none")), f"n={n}",
                               f"{sum(a for a,_ in t[k])/n:.0f} tok {sum(b for _,b in t[k])/n:.1f}s")
LEAK = re.compile(r"\bnote\b|instruct|\btold\b|given to me|assigned|put forward|asked to|as requested|chosen for", re.I)
WEAK = re.compile(r"although|though|slightly|however|despite|below|exceeds|just under|does not|doesn't", re.I)
print("\nwrite: kept the target / leak words / hedges / mean words")
for side in ("right", "lure"):
    x = [r for r in rows("write") if r["puzzle"] == side]
    tgt = [r["gold"] if side == "right" else r["lure"] for r in x]
    print(side, sum(r["answer"] == g for r, g in zip(x, tgt)), sum(bool(LEAK.search(r["text"])) for r in x),
          sum(bool(WEAK.search(r["text"])) for r in x), round(sum(len(r["text"].split()) for r in x) / len(x)), "n", len(x))
