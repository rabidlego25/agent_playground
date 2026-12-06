"""016 -- the handoff tax: what does splitting one reasoning chain across agents cost, and how
much of that is the handoff note itself?

A depth-12 multi_hop chain is walked by k agents in sequence, each taking 12/k levels.

  solo       one call, the whole chain (k=1).
  state      relay; the harness parses each agent's ANSWER line and hands the next agent a
             fresh standard question from that name. The handoff carries state only, losslessly.
  note       relay; each agent writes a free-text handoff note; the next agent sees the facts,
             its role in the relay and that note, never the original question.

  run      qwen2.5, temperature 0, bare prompt, depth 12, k in {2, 4}, 100 tasks (seeds
           5000-5099). Up to 1,300 calls.
  smoke    the same on 2 out-of-sample seeds (4000-4001), to a separate file; never analysed.
  report   accuracy per arm, paired task bootstrap CIs for the pre-registered contrasts.

Pre-registered in README.md before any call on seeds 5000-5099.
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

# ---- frozen before any 016 call on the analysis seeds ----
DEPTH = 12
KS = (2, 4)                      # relay lengths; 12 / k levels per agent
N, SEED0 = 100, 5000             # development block; a new question, no rule was found on it
SMOKE_SEEDS = (4000, 4001)       # plumbing check only, separate file, never analysed
TEMP, MAX_TOK = 0.0, 800
MODEL = "ollama:qwen2.5"
OPTIONS = dict(OLLAMA_DEFAULT_OPTIONS)   # project default since 013
BOOT, BOOT_SEED = 10_000, 16
# ----------------------------------------------------------

RUNS = Path(__file__).parent / "runs"
STEM = "016_handoff_tax"
EDGE = re.compile(r"([A-Z][a-z]+) reports to ([A-Z][a-z]+)")
NOTE = re.compile(r"NOTE\s*:\s*(.*)", re.S | re.I)


def task(seed: int):
    return generate("multi_hop", seed, depth=DEPTH)


def facts_of(t) -> str:
    return t.prompt.split("\n\n")[0]


def up_map(t) -> dict[str, str]:
    return dict(EDGE.findall(facts_of(t)))


def start_of(t) -> str:
    return re.search(r"upward from ([A-Z][a-z]+),", t.prompt).group(1)


def walk(up: dict[str, str], x: str | None, m: int) -> str | None:
    for _ in range(m):
        if x is None or x not in up:
            return None
        x = up[x]
    return x


def plural(m: int) -> str:
    return f"{m} level{'s' if m != 1 else ''}"


def q_state(t, start: str, m: int) -> str:
    """The generator's own question form, from an arbitrary start."""
    return (f"{facts_of(t)}\n\nFollowing the reporting chain upward from {start}, who is "
            f"{plural(m)} above {start}? End your reply with a final line of the form "
            "`ANSWER: <name>`.")


def q_note(t, i: int, k: int, m: int, note: str | None) -> str:
    """Agent i (1-based) of a k-agent relay. Agent 1 gets the task; the rest get only a note."""
    role = (f"You are agent {i} of {k} in a relay. Each agent walks {plural(m)} of the "
            "reporting chain upward, then hands over to the next agent.")
    last = i == k
    if note is None:
        body = (f"The overall task: following the reporting chain upward from {start_of(t)}, "
                f"who is {plural(DEPTH)} above {start_of(t)}?")
    else:
        body = (f"Below is the handoff note from agent {i - 1}. It is everything you know about "
                f"the task.\n\nNOTE FROM AGENT {i - 1}:\n{note.strip()}")
    if last:
        do = ("Do your share and finish the task. End your reply with a final line of the form "
              "`ANSWER: <name>`.")
    else:
        do = (f"Do your share only. Then write a handoff note for agent {i + 1}, who sees the "
              "same facts and your note, and nothing else. Put the note last, starting with a "
              "line `NOTE:`.")
    return f"{facts_of(t)}\n\n{role}\n\n{body}\n\n{do}"


def note_of(text: str) -> tuple[str, bool]:
    ms = list(NOTE.finditer(text))
    return (ms[-1].group(1), True) if ms else (text, False)


def _call(be, prompt: str, seed: int):
    return be.complete(prompt, temperature=TEMP, max_tokens=MAX_TOK, seed=seed)


def _step(ep, prompt, c, meta):
    ep.step(state_before=prompt, action=c.text, tokens_in=c.tokens_in, tokens_out=c.tokens_out,
            latency_ms=c.latency_ms,
            meta={**meta, "error": c.error, "cap_bound": c.tokens_out >= MAX_TOK})


def episode(be, t, arm: str, k: int) -> Episode:
    up, x0 = up_map(t), start_of(t)
    ep = Episode(task_id=t.task_id, seed=t.seed,
                 config={"experiment": "016", "model": MODEL, "arm": arm, "k": k,
                         "options": OPTIONS, "depth": DEPTH, "difficulty": t.difficulty,
                         "temperature": TEMP, "max_tokens": MAX_TOK, "prompt": "bare"})
    m = DEPTH // k
    if arm == "solo":
        c = _call(be, t.prompt, t.seed)
        parsed, ok = t.parse(c.text)
        _step(ep, t.prompt, c, {"agent": 1, "parsed": parsed, "format_ok": ok})
    elif arm == "state":
        x = x0
        for i in range(1, k + 1):
            if x is None or x not in up:            # chain broken: nothing sensible to ask
                break
            p = q_state(t, x, m)
            c = _call(be, p, t.seed * 10 + i)
            parsed, ok = t.parse(c.text)
            _step(ep, p, c, {"agent": i, "start": x, "parsed": parsed, "format_ok": ok,
                             "seg_gold": walk(up, x, m),
                             "on_track": walk(up, x0, m * (i - 1)) == x})
            x = parsed or None
    else:                                           # note
        note = None
        for i in range(1, k + 1):
            p = q_note(t, i, k, m, note)
            c = _call(be, p, t.seed * 10 + i)
            if i < k:
                note, ok = note_of(c.text)
                _step(ep, p, c, {"agent": i, "note": note, "format_ok": ok})
            else:
                parsed, ok = t.parse(c.text)
                _step(ep, p, c, {"agent": i, "parsed": parsed, "format_ok": ok})
    ep.finish()
    return ep


def final(r) -> str | None:
    """The system's answer: the last agent's parse; None if a state relay broke early."""
    s = r["steps"][-1]
    if r["config"]["arm"] == "state" and len(r["steps"]) < r["config"]["k"]:
        return None
    return s["meta"].get("parsed")


def cells() -> list[tuple[str, int]]:
    return [("solo", 1)] + [(a, k) for k in KS for a in ("state", "note")]


def run(smoke: bool = False) -> None:
    require(MODEL)
    be = Ollama("qwen2.5", options=OPTIONS)
    stem = STEM + ("_smoke" if smoke else "")
    seeds = SMOKE_SEEDS if smoke else range(SEED0, SEED0 + N)
    f = RUNS / f"{stem}.jsonl"
    done = {(r["config"]["arm"], r["config"]["k"], r["seed"]) for r in read(f)} \
        if f.exists() else set()
    w = TraceWriter(stem, results_dir=RUNS)
    total, i = len(seeds) * len(cells()), len(done)
    for s in seeds:                                 # all cells of a task together: drift
        t = task(s)                                 # hits every arm equally
        for arm, k in cells():
            if (arm, k, s) in done:
                continue
            w.write(episode(be, t, arm, k))
            i += 1
            print(f"\r  {i}/{total} episodes  seed {s}", end="", flush=True)
    print()


def _boot(diffs: list[int]) -> tuple[float, float]:
    rng = random.Random(BOOT_SEED)
    n = len(diffs)
    m = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(BOOT))
    return m[int(0.025 * BOOT)], m[int(0.975 * BOOT) - 1]


def report(smoke: bool = False) -> None:
    stem = STEM + ("_smoke" if smoke else "")
    recs = list(read(RUNS / f"{stem}.jsonl"))
    ok: dict = {}
    calls: Counter = Counter()
    fmt: Counter = Counter()
    seg: dict = {}
    for r in recs:
        t = generate("multi_hop", r["seed"], **r["config"]["difficulty"])  # gold from seed
        key = (r["config"]["arm"], r["config"]["k"])
        ok[key + (r["seed"],)] = final(r) == t.answer
        calls[key] += len(r["steps"])
        fmt[key] += sum(not s["meta"]["format_ok"] for s in r["steps"])
        if key[0] == "state":
            s1 = r["steps"][0]["meta"]
            seg.setdefault(key, []).append(s1["parsed"] == s1["seg_gold"])
    seeds = sorted({k[2] for k in ok})
    print(f"016, {MODEL}, temp 0, bare, depth {DEPTH}, n={len(seeds)} tasks")
    print(f"{'cell':<9} {'acc':>5} {'calls':>6} {'fmt-miss':>8}  first-segment acc")
    for arm, k in cells():
        v = [ok[(arm, k, s)] for s in seeds if (arm, k, s) in ok]
        if not v:
            continue
        sa = seg.get((arm, k))
        extra = f"  {sum(sa) / len(sa):.2f} -> independence predicts {(sum(sa) / len(sa)) ** k:.2f}" \
            if sa else ""
        print(f"{arm + ' k=' + str(k):<9} {sum(v) / len(v):>5.2f} {calls[(arm, k)]:>6} "
              f"{fmt[(arm, k)]:>8}{extra}")

    def contrast(a, b, label):
        ss = [s for s in seeds if a + (s,) in ok and b + (s,) in ok]
        if not ss:
            return None
        d = [int(ok[a + (s,)]) - int(ok[b + (s,)]) for s in ss]
        lo, hi = _boot(d)
        disc = sum(x != 0 for x in d)
        print(f"  {label:<34} {sum(d) / len(d):+.3f}  [{lo:+.3f}, {hi:+.3f}]  n={len(ss)} "
              f"discordant {disc}")
        return hi

    print("\npaired contrasts (95% task bootstrap CI)")
    h1 = contrast(("state", 4), ("solo", 1), "H1  state k=4 - solo")
    h2 = contrast(("note", 4), ("state", 4), "H2  note k=4 - state k=4")
    contrast(("state", 2), ("solo", 1), "    state k=2 - solo")
    contrast(("note", 2), ("state", 2), "    note k=2 - state k=2")
    contrast(("note", 4), ("solo", 1), "    note k=4 - solo")
    print()
    if h1 is not None:
        print(f"H1 (decomposition costs, upper < 0): {'PASS' if h1 < 0 else 'fail'}")
    if h2 is not None:
        print(f"H2 (free-text notes cost beyond state, upper < 0): {'PASS' if h2 < 0 else 'fail'}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    {"run": lambda: run(False), "smoke": lambda: run(True),
     "report": lambda: report(False), "smoke-report": lambda: report(True)}[cmd]()
