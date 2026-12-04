"""013 -- does a parser-based self-consistency filter close 006's selection gap on fresh seeds?

006 left a 0.102 gap between its oracle (0.979: some draw is right) and its k=15 plurality vote
(0.877). On 2026-12-04, inspecting the stored 5000-series draws, the filter below closed ~70%
of it (0.876 -> 0.949), and at k=3 lifted the vote 0.773 -> 0.895. That rule was found by
inspection, so this run confirms it on the locked held-out seeds 9000-9079, pre-registered in
README.md before any draw.

  stored    re-apply the frozen filter to the 5000-series draws (004 + 006), as the reference
  samples   K=3 fresh B1n draws per task on seeds 9000-9079, 006's model/prompt/temp/cap
  report    plain vs filtered vote at k=3, paired task-level bootstrap, vs the pre-registration

The filter needs no gold: it walks the draw's OWN cited "X reports to Y" edges from the subject
for the depth the question states, and keeps the draw only if that walk lands on its answer.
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

from _lab import require                              # noqa: E402
from lib.tasks import generate                        # noqa: E402
from lib.trace import Episode, TraceWriter, read      # noqa: E402

# ---- frozen before any 013 draw (see README "Pre-registration") ----
N, DEPTH, TEMP, K = 80, 4, 0.7, 3
SEED0 = 9000                     # held-out block 9000-9399, locked 2026-11-29; first use
MODEL = "ollama:qwen2.5"
MAX_TOK = 800                    # 004/006's cap
SEED_BLOCK = 300                 # 004/006's sample-seed offset: seed*10 + 300 + j
BOOT, BOOT_SEED = 10_000, 13
PREDICTED_GAIN = 0.12            # stored k=3: 0.773 -> 0.895
PREDICTED_BAND = (0.06, 0.18)
# ---------------------------------------------------------------------

HERE = Path(__file__).parent
RUNS = HERE / "runs"
ONE = ROOT / "experiments" / "001-deliberation"
STORED = [ROOT / "experiments/004-prompt-ceiling/runs/004_samples.jsonl",
          ROOT / "experiments/006-ensemble-asymptote/runs/006_samples_ext.jsonl"]

EDGE = re.compile(r"([A-Z][a-z]+) reports to ([A-Z][a-z]+)")
QUESTION = re.compile(r"upward from ([A-Z][a-z]+), who is (\d+) levels? above")


def _prompt_from_001(name: str) -> str:
    src = ONE / "run.py"
    ns: dict = {"__file__": str(src), "__name__": "_experiment_001"}
    exec(compile(src.read_text(), str(src), "exec"), ns)
    return ns[name]


B1N = _prompt_from_001("B_ONE_N")


def consistent(prompt: str, action: str, parsed: str | None) -> bool:
    """True if the draw's own cited chain, walked `depth` hops up from the subject, ends on
    its answer. Reads only the prompt and the draw -- never the facts list or gold."""
    m = QUESTION.search(prompt)
    if m is None or not parsed:
        return False
    x, hops = m.group(1), int(m.group(2))
    up = dict(EDGE.findall(action))
    for _ in range(hops):
        x = up.get(x)
        if x is None:
            return False
    return x == parsed


def vote_score(answers: list[str | None], gold: str) -> float:
    """Plurality over parsed answers; a tie scores the fraction of tied answers that are
    gold (006's and the 2026-12-04 inspection's convention). No answers scores 0."""
    c = Counter(a for a in answers if a)
    if not c:
        return 0.0
    top = max(c.values())
    tied = [a for a in c if c[a] == top]
    return sum(a == gold for a in tied) / len(tied)


def filtered_score(rows: list[tuple[str | None, bool]], gold: str) -> float:
    """Vote over consistent draws; if none is consistent, fall back to the plain vote."""
    keep = [a for a, ok in rows if ok] or [a for a, _ in rows]
    return vote_score(keep, gold)


def tasks():
    return [generate("multi_hop", SEED0 + s, depth=DEPTH) for s in range(N)]


def _done(stem: str) -> set[str]:
    f = RUNS / f"{stem}.jsonl"
    return {e["task_id"] for e in read(f)} if f.exists() else set()


def phase_samples(pinned: bool = False) -> None:
    """pinned=False reproduces the pre-registered run: server defaults (options={}), which on
    0.40.19 means no repeat penalty. pinned=True is the 2026-12-04 re-run under lib's
    OLLAMA_DEFAULT_OPTIONS, the configuration every stored baseline used."""
    from lib.models import OLLAMA_DEFAULT_OPTIONS, Ollama
    stem = "013_samples_pinned" if pinned else "013_samples"
    opts = dict(OLLAMA_DEFAULT_OPTIONS) if pinned else {}
    seen = _done(stem)
    require(MODEL)
    b = Ollama("qwen2.5", options=opts)
    w = TraceWriter(stem, results_dir=RUNS)
    todo = [t for t in tasks() if t.task_id not in seen]
    for i, t in enumerate(todo):
        ep = Episode(task_id=t.task_id, seed=t.seed,
                     config={"experiment": "013", "phase": "samples", "model": MODEL,
                             "k": K, "depth": DEPTH, "temperature": TEMP,
                             "difficulty": t.difficulty, "prompt": "B1n",
                             "max_tokens": MAX_TOK, "options": opts})
        prompt = B1N.format(original=t.prompt)
        for j in range(K):
            c = b.complete(prompt, temperature=TEMP, max_tokens=MAX_TOK,
                           seed=t.seed * 10 + SEED_BLOCK + j)
            parsed, fmt_ok = t.parse(c.text)
            ep.step(state_before=prompt, action=c.text, tokens_in=c.tokens_in,
                    tokens_out=c.tokens_out, latency_ms=c.latency_ms,
                    meta={"sample": j, "parsed": parsed, "format_ok": fmt_ok,
                          "consistent": consistent(t.prompt, c.text, parsed),
                          "error": c.error, "cap_bound": c.tokens_out >= MAX_TOK})
        ep.finish(verdict=None, outcome=None)   # no system answer here; gold is regenerated
        w.write(ep)
        print(f"\r  samples {len(seen) + i + 1}/{N}", end="", flush=True)
    print()


def _rows(records, k: int | None = None):
    """Per task: (gold regenerated from seed, [(parsed, consistent), ...])."""
    out = []
    for r in records:
        d = r["config"]["difficulty"]
        assert "above" in d, f"{r['task_id']}: pre-shortcut-fix record"
        gold = generate("multi_hop", r["seed"], depth=d["depth"]).answer
        steps = r["steps"] if k is None else r["steps"][:k]
        out.append((gold, [(s["meta"]["parsed"],
                            consistent(s["state_before"], s["action"], s["meta"]["parsed"]))
                           for s in steps]))
    return out


def _boot(diffs: list[float]) -> tuple[float, float]:
    rng = random.Random(BOOT_SEED)
    n = len(diffs)
    means = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(BOOT))
    return means[int(0.025 * BOOT)], means[int(0.975 * BOOT) - 1]


def _confusion(rows) -> Counter:
    c = Counter()
    for gold, draws in rows:
        for a, ok in draws:
            c[(a == gold, ok)] += 1
    return c


def phase_stored() -> None:
    """Reference numbers on the 5000-series draws, under this file's frozen filter."""
    by_task: dict[str, dict] = {}
    for f in STORED:
        for r in read(f):
            t = by_task.setdefault(r["task_id"], {**r, "steps": []})
            t["steps"].extend(r["steps"])
    rows = _rows(by_task.values())
    n = len(rows)
    print(f"stored: {n} tasks x {Counter(len(d) for _, d in rows)} draws")
    print(f"  k=15  plain {sum(vote_score([a for a, _ in d], g) for g, d in rows) / n:.3f}"
          f"  filtered {sum(filtered_score(d, g) for g, d in rows) / n:.3f}"
          f"  oracle {sum(any(a == g for a, _ in d) for g, d in rows) / n:.3f}")
    c = _confusion(rows)
    print(f"  wrong rejected {c[(False, False)]}/{c[(False, False)] + c[(False, True)]}"
          f"  correct rejected {c[(True, False)]}/{c[(True, False)] + c[(True, True)]}")


def report(stem: str = "013_samples") -> None:
    f = RUNS / f"{stem}.jsonl"
    recs = list(read(f))
    rows = _rows(recs, K)
    n = len(rows)
    plain = [vote_score([a for a, _ in d], g) for g, d in rows]
    filt = [filtered_score(d, g) for g, d in rows]
    diffs = [b - a for a, b in zip(plain, filt)]
    lo, hi = _boot(diffs)
    gain = sum(diffs) / n
    c = _confusion(rows)
    wr = c[(False, False)] / max(1, c[(False, False)] + c[(False, True)])
    cr = c[(True, False)] / max(1, c[(True, False)] + c[(True, True)])
    solo = sum(a == g for g, d in rows for a, _ in d) / (n * K)
    oracle = sum(any(a == g for a, _ in d) for g, d in rows) / n
    env = recs[0].get("env", {})
    print(f"013, {MODEL}, B1n, seeds {SEED0}-{SEED0 + n - 1}, n={n} tasks x k={K}, "
          f"ollama {env.get('ollama', '?')}")
    print(f"  solo {solo:.3f}  plain vote {sum(plain) / n:.3f}  filtered {sum(filt) / n:.3f}"
          f"  oracle {oracle:.3f}")
    print(f"  H1 gain {gain:+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]  (task bootstrap, B={BOOT})"
          f"  -> {'CONFIRMED' if lo > 0 else 'NOT confirmed'}")
    inband = PREDICTED_BAND[0] <= gain <= PREDICTED_BAND[1]
    print(f"  H2 predicted {PREDICTED_GAIN:+.2f} in {PREDICTED_BAND} -> "
          f"{'inside' if inband else 'OUTSIDE'}")
    print(f"  H3 wrong rejected {wr:.3f} (>=0.80)  correct rejected {cr:.3f} (<=0.05) -> "
          f"{'CONFIRMED' if wr >= 0.80 and cr <= 0.05 else 'NOT confirmed'}")
    flips = Counter((a > b) - (a < b) for a, b in zip(plain, filt))
    print(f"  tasks where filter helps {flips[-1]}, hurts {flips[1]}, ties {flips[0]}")
    errs = sum(1 for r in recs for s in r["steps"] if s["meta"]["error"])
    caps = sum(1 for r in recs for s in r["steps"] if s["meta"]["cap_bound"])
    print(f"  call errors {errs}, cap-bound {caps}")


# ---- post-hoc diagnostic, added 2026-12-04 AFTER the report (not pre-registered) ----
# The held-out solo rate came back 0.487 against 0.692 stored. Seeds or ollama upgrade?
# Re-draw 5000-series tasks with 004's exact sample seeds (seed*10 + 300 + j, j=0..2):
# same task, prompt, temperature and seed as the stored draws; only ollama differs.
DIAG_N = 30


CLASSIC = {"repeat_penalty": 1.1, "repeat_last_n": 64, "top_k": 40, "top_p": 0.9}


def phase_diag(pinned: bool = False) -> None:
    """pinned=True: diagnostic 3, after diag_temp0.py found 0.40.19 dropped the 1.1 repeat
    penalty. Same 30 tasks and seeds, with 0.30.10's classic defaults sent explicitly."""
    from lib.models import Ollama
    stem = "013_diag_5000_pinned" if pinned else "013_diag_5000"
    seen = _done(stem)
    b = Ollama("qwen2.5", options=CLASSIC if pinned else {})   # {}: server defaults, as run
    w = TraceWriter(stem, results_dir=RUNS)
    todo = [generate("multi_hop", 5000 + s, depth=DEPTH) for s in range(DIAG_N)]
    todo = [t for t in todo if t.task_id not in seen]
    for i, t in enumerate(todo):
        ep = Episode(task_id=t.task_id, seed=t.seed,
                     config={"experiment": "013", "phase": "diag_5000", "model": MODEL,
                             "k": K, "depth": DEPTH, "temperature": TEMP,
                             "difficulty": t.difficulty, "prompt": "B1n",
                             "max_tokens": MAX_TOK, "post_hoc": True,
                             "options": CLASSIC if pinned else None})
        prompt = B1N.format(original=t.prompt)
        for j in range(K):
            c = b.complete(prompt, temperature=TEMP, max_tokens=MAX_TOK,
                           seed=t.seed * 10 + SEED_BLOCK + j)
            parsed, fmt_ok = t.parse(c.text)
            ep.step(state_before=prompt, action=c.text, tokens_in=c.tokens_in,
                    tokens_out=c.tokens_out, latency_ms=c.latency_ms,
                    meta={"sample": j, "parsed": parsed, "format_ok": fmt_ok,
                          "consistent": consistent(t.prompt, c.text, parsed),
                          "error": c.error, "cap_bound": c.tokens_out >= MAX_TOK})
        ep.finish()
        w.write(ep)
        print(f"\r  diag {len(seen) + i + 1}/{DIAG_N}", end="", flush=True)
    print()


def diag_report(stem: str = "013_diag_5000") -> None:
    """Same tasks and seeds: stored (ollama 0.30.10, 004's j=0..2) vs today's re-draw."""
    old = {r["task_id"]: r for r in read(STORED[0])}
    new = list(read(RUNS / f"{stem}.jsonl"))
    o_rows = _rows([old[r["task_id"]] for r in new], K)
    n_rows = _rows(new, K)
    n = len(new)
    same = sum(a["action"] == b["action"] for r in new
               for a, b in zip(old[r["task_id"]]["steps"][:K], r["steps"]))
    for name, rows in (("stored 0.30.10", o_rows), ("redraw 0.40.19", n_rows)):
        solo = [sum(a == g for a, _ in d) / K for g, d in rows]
        print(f"  {name}: solo {sum(solo) / n:.3f}  plain {sum(vote_score([a for a, _ in d], g) for g, d in rows) / n:.3f}"
              f"  filtered {sum(filtered_score(d, g) for g, d in rows) / n:.3f}")
    diffs = [sum(a == g for a, _ in dn) / K - sum(a == g for a, _ in do) / K
             for (g, do), (_, dn) in zip(o_rows, n_rows)]
    lo, hi = _boot(diffs)
    print(f"  solo change {sum(diffs) / n:+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}], n={n} tasks;"
          f" identical draw text {same}/{n * K}")


if __name__ == "__main__":
    {"stored": phase_stored, "samples": phase_samples, "report": report,
     "diag": phase_diag, "diag_report": diag_report,
     "diag_pinned": lambda: phase_diag(pinned=True),
     "diag_pinned_report": lambda: diag_report("013_diag_5000_pinned"),
     "samples_pinned": lambda: phase_samples(pinned=True),
     "report_pinned": lambda: report("013_samples_pinned")}[sys.argv[1]]()
