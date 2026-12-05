"""015 -- replicate 014 H2: does the repeat penalty hurt qwen2.5 at depth 16 (and 20)?

014 found -0.16 [-0.28, -0.06] at depth 16 (n=50), next to +0.10 at depth 12. One
pre-registered test on fresh seeds decides whether it is real.

  run      qwen2.5, temperature 0, bare prompt; depths 16/20 x penalty on/off x 150 tasks
           (seeds 9150-9299, held-out block), on/off interleaved per task. 600 calls.
  report   per depth: accuracy on/off, paired task bootstrap CI of (on - off), positions.

Pre-registered in README.md before any call.
"""
from __future__ import annotations

import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from _lab import require                                        # noqa: E402
from lib.models import OLLAMA_DEFAULT_OPTIONS, Ollama           # noqa: E402
from lib.tasks import generate                                  # noqa: E402
from lib.trace import Episode, TraceWriter, read                # noqa: E402

# ---- frozen before any 015 call ----
DEPTHS = (16, 20)
N, SEED0 = 150, 9150             # held-out block 9000-9399; 013: 9000-9079, 014: 9100-9149
TEMP, MAX_TOK = 0.0, 800         # 800 not 400: a depth-16 chain must not hit the cap
MODEL = "ollama:qwen2.5"
ON = dict(OLLAMA_DEFAULT_OPTIONS)                      # repeat_penalty 1.1, last_n 64, ...
OFF = {**OLLAMA_DEFAULT_OPTIONS, "repeat_penalty": 1.0}  # differs in the penalty only
ARMS = {"on": ON, "off": OFF}
BOOT, BOOT_SEED = 10_000, 15
# -------------------------------------

RUNS = Path(__file__).parent / "runs"
STEM = "015_penalty_depth16"
EDGE = re.compile(r"([A-Z][a-z]+) reports to ([A-Z][a-z]+)")


def tasks(depth: int):
    return [generate("multi_hop", SEED0 + s, depth=depth) for s in range(N)]


def chain_of(t) -> list[str]:
    """The true chain from the subject to the root, read from the task's own facts."""
    facts = t.prompt.split("\n\n")[0]
    up = dict(EDGE.findall(facts))
    x = re.search(r"upward from ([A-Z][a-z]+),", t.prompt).group(1)
    out = [x]
    while x in up:
        x = up[x]
        out.append(x)
    return out


def position(t, parsed: str | None, depth: int) -> str:
    """Where the answer sits relative to gold on the true chain."""
    ch = chain_of(t)
    if not parsed or parsed not in ch:
        return "off"
    k = ch.index(parsed) - depth
    return "exact" if k == 0 else ("early" if k < 0 else "over")


def run() -> None:
    require(MODEL)
    backends = {a: Ollama("qwen2.5", options=o) for a, o in ARMS.items()}
    f = RUNS / f"{STEM}.jsonl"
    done = {(r["config"]["depth"], r["config"]["arm"], r["seed"]) for r in read(f)} \
        if f.exists() else set()
    w = TraceWriter(STEM, results_dir=RUNS)
    total, i = len(DEPTHS) * N * 2, len(done)
    for depth in DEPTHS:
        for t in tasks(depth):
            for arm in ("on", "off"):           # interleaved: drift hits both arms equally
                if (depth, arm, t.seed) in done:
                    continue
                ep = Episode(task_id=t.task_id, seed=t.seed,
                             config={"experiment": "015", "model": MODEL, "arm": arm,
                                     "options": ARMS[arm], "depth": depth,
                                     "difficulty": t.difficulty, "temperature": TEMP,
                                     "max_tokens": MAX_TOK, "prompt": "bare"})
                c = backends[arm].complete(t.prompt, temperature=TEMP, max_tokens=MAX_TOK,
                                           seed=t.seed)
                parsed, fmt_ok = t.parse(c.text)
                ep.step(state_before=t.prompt, action=c.text, tokens_in=c.tokens_in,
                        tokens_out=c.tokens_out, latency_ms=c.latency_ms,
                        meta={"parsed": parsed, "format_ok": fmt_ok, "error": c.error,
                              "cap_bound": c.tokens_out >= MAX_TOK,
                              "position": position(t, parsed, depth)})
                ep.finish()
                w.write(ep)
                i += 1
                print(f"\r  {i}/{total}  depth {depth}", end="", flush=True)
    print()


def _boot(diffs: list[int]) -> tuple[float, float]:
    rng = random.Random(BOOT_SEED)
    n = len(diffs)
    m = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(BOOT))
    return m[int(0.025 * BOOT)], m[int(0.975 * BOOT) - 1]


def report() -> None:
    recs = list(read(RUNS / f"{STEM}.jsonl"))
    cell: dict = {}
    for r in recs:
        d = r["config"]["depth"]
        t = generate("multi_hop", r["seed"], **r["config"]["difficulty"])
        s = r["steps"][0]
        ok = s["meta"]["parsed"] == t.answer                    # gold regenerated from seed
        cell[(d, r["config"]["arm"], r["seed"])] = (ok, position(t, s["meta"]["parsed"], d),
                                                    s["meta"]["cap_bound"], s["tokens_out"])
    print(f"015, {MODEL}, temp 0, bare, n={N} tasks per depth, seeds {SEED0}-{SEED0 + N - 1}")
    print(f"{'depth':>5} {'off':>6} {'on':>6} {'on-off':>7}  {'95% CI':<17} "
          f"{'early off/on':>12} {'over off/on':>11} {'offch off/on':>12} {'cap':>5} {'tok off/on':>10}")
    res = {}
    for d in DEPTHS:
        seeds = [s for s in range(SEED0, SEED0 + N) if (d, "on", s) in cell and (d, "off", s) in cell]
        if not seeds:
            continue
        on = [cell[(d, "on", s)] for s in seeds]
        off = [cell[(d, "off", s)] for s in seeds]
        diffs = [int(a[0]) - int(b[0]) for a, b in zip(on, off)]
        lo, hi = _boot(diffs)
        po, pf = Counter(x[1] for x in on), Counter(x[1] for x in off)
        caps = sum(x[2] for x in on + off)
        to = sum(x[3] for x in off) / len(off)
        tn = sum(x[3] for x in on) / len(on)
        g = sum(diffs) / len(diffs)
        res[d] = (g, lo, hi, pf["early"], po["early"])
        print(f"{d:>5} {sum(x[0] for x in off) / len(off):>6.2f} {sum(x[0] for x in on) / len(on):>6.2f}"
              f" {g:>+7.3f}  [{lo:+.3f}, {hi:+.3f}]"
              f" {pf['early']:>5}/{po['early']:<6} {pf['over']:>4}/{po['over']:<6}"
              f" {pf['off']:>5}/{po['off']:<6} {caps:>5} {to:>5.0f}/{tn:<4.0f}")
    print()
    for d, name in ((16, "H1 (primary)"), (20, "H2 (secondary)")):
        if d in res:
            g, lo, hi, eo, en = res[d]
            print(f"{name} depth {d} (on < off, CI hi < 0): "
                  f"{'CONFIRMED' if hi < 0 else 'not confirmed'}")
    if 16 in res:
        print(f"H3 depth 16 early stops off/on: {res[16][3]}/{res[16][4]} "
              f"({'more with penalty on' if res[16][4] > res[16][3] else 'not more'})")
    errs = sum(1 for r in recs if r["steps"][0]["meta"]["error"])
    print(f"call errors {errs}, records {len(recs)}")


if __name__ == "__main__":
    {"run": run, "report": report}[sys.argv[1]]()
