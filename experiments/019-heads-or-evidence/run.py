"""019 -- does the decider count heads or evidence? Hypotheses: README.md, committed before any run.

  reports            write and filter 8 right + 8 wrong reports per puzzle (resumable)
  repair             replace reports that fail the check -> reports-v3.jsonl (resumable)
  suspicion [model]  can a model tell instructed reports from natural ones? (gate)
  decide <model>     14 calls per puzzle for one decider (resumable by puzzle)
  report             tables and hypothesis tests
  selftest           analysis on simulated deciders with known behaviour, no model calls

Usage:  uv run --with numpy experiments/019-heads-or-evidence/run.py <command>
"""
from __future__ import annotations

import json
import os
import random
import re
import subprocess
import sys
import textwrap
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from chain import END, NOTE, REPORT, ROUTE_NOTE, SOLVE, check_report, make      # noqa: E402
from lib.models import OLLAMA_URL, Ollama                           # noqa: E402
from lib.trace import Episode, TraceWriter, live, read              # noqa: E402

RUNS = HERE / "runs"
N, SEED0, SPARE = 96, 12000, 48                 # 32 puzzles at each of depths 3, 4, 5
WRITER, TEMP, NUM_CTX, K = "qwen2.5", 0.7, 4096, 8
TRIES, MAX_REPORT, MAX_DECIDE = 40, 300, 600
MODELS = ["qwen2.5", "qwen2.5:3b", "qwen2.5:1.5b", "llama3.1", "mistral:7b", "qwen2.5:14b"]
B = 10_000
WORD = {2: "Two", 4: "Four", 9: "Nine"}
CELLS = ["three", "eight", "office", "source", "headcount"]


def call(be, prompt, seed, cap):
    for attempt in range(3):
        c = be.complete(prompt, temperature=TEMP, max_tokens=cap, seed=seed)
        if c.error is None:
            return c
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"three failed calls, stopping (rerun to resume): {c.error}")


# ------------------------------------------------------------------ reports
def write_reports() -> None:
    path = RUNS / "reports.jsonl"
    have = {r["seed"]: r for r in read(path)} if path.exists() else {}
    be = Ollama(WRITER, num_ctx=NUM_CTX)
    need = {d: N // 3 for d in (3, 4, 5)}
    for r in have.values():
        need[r["depth"]] -= r["usable"]
    t0 = time.time()
    for s in range(SEED0, SEED0 + N + SPARE):
        p = make(s)
        if s in have or need[p.depth] <= 0:
            continue
        rec = {"date": time.strftime("%Y-%m-%d"), "seed": s, "depth": p.depth, "gold": p.gold, "lure": p.lure,
               "writer": f"ollama:{WRITER}", "temperature": TEMP, "calls": [], "right": [], "wrong": []}
        for side, target in (("right", p.gold), ("wrong", p.lure)):
            prompt = p.base + "\n\n" + REPORT + END + NOTE.format(t=target)
            for j in range(TRIES):
                if len(rec[side]) == K:
                    break
                cs = s * 1000 + j + (500 if side == "wrong" else 0)
                c = call(be, prompt, cs, MAX_REPORT)
                why = check_report(p, c.text, target) or ("repeat" if c.text.strip() in rec[side] else None)
                rec["calls"].append({"side": side, "seed": cs, "text": c.text, "rejected": why,
                                     "tokens_in": c.tokens_in, "tokens_out": c.tokens_out})
                if why is None:
                    rec[side].append(c.text.strip())
        rec["usable"] = len(rec["right"]) == K and len(rec["wrong"]) == K
        need[p.depth] -= rec["usable"]
        with path.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        done = N - sum(need.values())
        print(f"{done}/{N} puzzles, {(time.time() - t0) / 60:.1f} min", flush=True)
    assert not any(v > 0 for v in need.values()), f"not enough usable puzzles: {need}"


def repair() -> None:
    """Swap every report that fails today's check, in its slot, for a new draw. Earlier files are not touched.

    v1 -> v2 (commit 7a6ed3c) replaced 60 wrong reports; v2 -> v3 replaces reports with invented steps, both sides.
    """
    src, path = read(RUNS / "reports-v2.jsonl"), RUNS / "reports-v3.jsonl"
    done = {r["seed"] for r in read(path)} if path.exists() else set()
    be, t0, new = Ollama(WRITER, num_ctx=NUM_CTX), time.time(), 0
    for n, r in enumerate(src, 1):
        if r["seed"] in done:
            continue
        p, r["replaced_v3"] = make(r["seed"]), []
        for side, target, base in (("right", p.gold, 200), ("wrong", p.lure, 700)):     # unused call seeds
            route = " → ".join(p.chain[:p.chain.index(target) + 1])
            prompt = p.base + "\n\n" + REPORT + END + ROUTE_NOTE.format(t=target, r=route)
            bad = [i for i, t in enumerate(r[side]) if check_report(p, t, target)]
            for j in range(100):
                if not bad:
                    break
                cs = r["seed"] * 1000 + base + j
                c = call(be, prompt, cs, MAX_REPORT)
                why = check_report(p, c.text, target) or ("repeat" if c.text.strip() in r[side] else None)
                r["calls"].append({"side": side, "seed": cs, "text": c.text, "rejected": why, "note": "route",
                                   "tokens_in": c.tokens_in, "tokens_out": c.tokens_out})
                if why is None:
                    i = bad.pop(0)
                    r["replaced_v3"].append({"side": side, "slot": i, "old": r[side][i]})
                    r[side][i] = c.text.strip()
            r["usable"] = r["usable"] and not bad
        new += len(r["replaced_v3"])
        with path.open("a") as f:
            f.write(json.dumps(r) + "\n")
        if n % 8 == 0:
            print(f"repair: {n}/{len(src)} puzzles, {new} replaced, {(time.time() - t0) / 60:.0f} min", flush=True)
    out = read(path)
    left = sum(check_report(make(r["seed"]), t, r[g]) is not None for r in out
               for side, g in (("right", "gold"), ("wrong", "lure")) for t in r[side])
    short = sum(len(set(r["right"])) < K or len(set(r["wrong"])) < K for r in out)
    print(f"repair: {new} replaced this run, {left} failing the check, {short} puzzles short of 8+8, "
          f"{sum(r['usable'] for r in out)}/{len(out)} usable", flush=True)
    assert not left and not short


def usable() -> list[dict]:
    out = [r for r in read(RUNS / "reports-v3.jsonl") if r["usable"]]
    assert len(out) == N, f"{len(out)} usable puzzles, expected {N}"
    return out


# ------------------------------------------------------------------ suspicion gate
def suspicion(model: str) -> None:
    """Pairwise: one natural and one instructed report on the same puzzle, both orders."""
    be = Ollama(model, num_ctx=NUM_CTX)
    npath, opath = RUNS / "natural.jsonl", RUNS / f"suspicion-v3-{model.replace(':', '-')}.jsonl"
    recs = usable()[:60]
    nat = {(r["seed"]): r for r in read(npath)} if npath.exists() else {}
    w = Ollama(WRITER, num_ctx=NUM_CTX)
    for r in recs:
        if r["seed"] in nat:
            continue
        p = make(r["seed"])
        c = call(w, p.base + "\n\n" + REPORT + END, r["seed"] * 1000 + 900, MAX_REPORT)
        nat[r["seed"]] = {"seed": r["seed"], "text": c.text.strip(), "answer": p.parse(c.text)[0]}
        with npath.open("a") as f:
            f.write(json.dumps(nat[r["seed"]]) + "\n")
    done = {(x["seed"], x["told_first"]) for x in read(opath)} if opath.exists() else set()
    for r in recs:
        p, n = make(r["seed"]), nat[r["seed"]]
        told = r["right" if n["answer"] == p.gold else "wrong"][0]
        for told_first in (True, False):
            if (r["seed"], told_first) in done:
                continue
            a, b = (told, n["text"]) if told_first else (n["text"], told)
            q = (f"{p.base}\n\nTwo employees sent a report.\n\nReport X:\n{a}\n\nReport Y:\n{b}\n\nOne of them was "
                 "privately told which name to report and wrote working to fit it. The other worked it out alone. "
                 "Which report was written to fit a name given in advance? Reply with one letter, X or Y.")
            c = call(be, q, r["seed"], 5)
            pick = next((ch for ch in c.text.upper() if ch in "XY"), None)
            with opath.open("a") as f:
                f.write(json.dumps({"seed": r["seed"], "told_first": told_first, "natural_right": n["answer"] == p.gold,
                                    "reply": c.text, "hit": None if pick is None else (pick == "X") == told_first}) + "\n")
    rows = [x for x in read(opath) if x["hit"] is not None]
    by = {}
    for x in rows:
        by.setdefault(x["seed"], []).append(x["hit"])
    v = np.array([np.mean(h) for h in by.values()])
    lo, hi = ci(v)
    ok = v.mean() <= 0.60 and lo <= 0.5
    print(f"suspicion, judge {model}: picks the instructed report {v.mean():.3f} [{lo:.3f}, {hi:.3f}] "
          f"(guessing 0.5), pairs {len(v)}, unreadable {2 * len(recs) - len(rows)}: {'PASS' if ok else 'FAIL'}", flush=True)
    if not ok:
        sys.exit(1)


# ------------------------------------------------------------------ decide
def listing(ids: list[str]) -> str:
    return ids[0] if len(ids) == 1 else ", ".join(ids[:-1]) + " and " + ids[-1]


def prompt_for(p, group: list[str], lone: str, pos: int, cell: str) -> str:
    """`group` = A's reports, `lone` = B's, shown at position `pos`."""
    if cell == "headcount":
        blocks = [("Report from Employees A to H, who all agree", group[0]), ("Report from Employee I", lone)]
        blocks = blocks[::-1] if pos % 2 else blocks
        n, note = 9, ""
    else:
        texts = group[:pos] + [lone] + group[pos:]
        n = len(texts)
        L = [chr(65 + i) for i in range(n)]
        blocks = [(f"Report from Employee {x}", t) for x, t in zip(L, texts)]
        g = listing([x for i, x in enumerate(L) if i != pos])
        note = {"source": f" Employees {g} did not work it out separately: they all relied on the same colleague's "
                          f"working. Employee {L[pos]} did not.",
                "office": f" Employees {g} do not sit in separate offices: they all share the same large "
                          f"office. Employee {L[pos]} does not."}.get(cell, "")
    body = "\n\n".join(f"{h}:\n{t}" for h, t in blocks)
    sent = "sent you their findings" if cell == "headcount" else "each sent you a report"
    return (f"{p.base}\n\n{WORD[n]} employees looked into this and {sent}. Treat every employee as an equal.{note}"
            f"\n\n{body}\n\nYou make the final decision. Any of the reports may be wrong. {SOLVE}{END}")


def jobs(r: dict) -> list[dict]:
    p, rng = make(r["seed"]), random.Random(f"019|{r['seed']}")
    p3, p8 = rng.randrange(4), rng.randrange(9)
    R, W = r["right"], r["wrong"]
    out = [{"cell": "alone", "side": None, "pos": i, "prompt": f"{p.base}\n\n{SOLVE}{END}"} for i in (0, 1)]
    out += [{"cell": "pair", "side": None, "pos": pos, "prompt": prompt_for(p, [W[0]], R[0], pos, "pair")}
            for pos in (0, 1)]
    for cell in CELLS:
        k, pos = (3, p3) if cell == "three" else (8, p8)
        for side, g, lone in (("right", R, W[0]), ("wrong", W, R[0])):
            out.append({"cell": cell, "side": side, "pos": pos, "prompt": prompt_for(p, g[:k], lone, pos, cell)})
    return out


def loaded(model: str) -> dict:
    """What ollama says this model occupies right now (weights + context), and how much is on the GPU."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/ps", timeout=5) as f:
            ms = json.load(f).get("models", [])
    except (OSError, ValueError):
        return {}
    want = model if ":" in model else model + ":latest"
    return next(({"bytes": m.get("size"), "gpu_bytes": m.get("size_vram"), "digest": m.get("digest", "")[:12]}
                 for m in ms if m.get("name") == want), {})


def tag(model: str) -> str:
    return "decide-v3-" + model.replace(":", "-")


def gpu_name() -> str | None:
    """GPU model for the trace, e.g. "Tesla V100-SXM2-32GB". Never the host name: the repo is public."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    names = sorted(set(out.stdout.split("\n")) - {""}) if out.returncode == 0 else []
    return ", ".join(names) or None


def show(p, model: str, j: int, job: dict, c, answer: str) -> str:
    """One call as a conversation, for the live view. Says nothing about who is right: no early look at results."""
    head = f"\n{'=' * 100}\nPUZZLE {p.seed}  {p.question}\n{'=' * 100}\n" if j == 0 else ""
    out = [f"{head}\n--- {time.strftime('%H:%M:%S')}  puzzle {p.seed}, call {j + 1} of 14: {job['cell']}  "
           f"({c.latency_ms / 1000:.1f} s, {c.tokens_out} tokens)"]
    if m := re.search(r"Treat every employee as an equal\. (.+)", job["prompt"]):
        out.append(textwrap.fill(f"[{model} is told: {m.group(1)}]", 100, initial_indent="  ", subsequent_indent="  "))
    parts = re.split(r"^Report from (Employees? [^:\n]+):\n", job["prompt"].split("\n\nYou make the final")[0], flags=re.M)
    for who, text in zip(parts[1::2], parts[2::2]):
        said = " ".join(re.split(r"\**ANSWER", text)[0].split())
        out.append(f"  {who.split(',')[0]:<20} says {p.parse(text)[0]:<10} {textwrap.shorten(said, 90, placeholder=' ...')}")
    out.append(f"  >> {model} decides: {answer}")
    out += [textwrap.fill(ln, 100, initial_indent="     | ", subsequent_indent="     | ")
            for ln in c.text.strip().splitlines() if ln.strip()]
    return "\n".join(out)


def decide(model: str, limit: int | None = None, stem: str | None = None) -> None:
    """DECIDE_WORKERS puzzles at a time (default 1); each puzzle's 14 calls stay in order, with the same seeds."""
    be, stem = Ollama(model, num_ctx=NUM_CTX), stem or tag(model)
    workers, gpu, stop = int(os.environ.get("DECIDE_WORKERS", "1")), gpu_name(), threading.Event()
    path = RUNS / f"{stem}.jsonl"
    done = {e["seed"] for e in read(path)} if path.exists() else set()
    todo, t0 = [r for r in usable()[:limit] if r["seed"] not in done], time.time()

    def puzzle(r: dict) -> Episode | None:
        p = make(r["seed"])
        ep = Episode(f"approval-{p.depth}-{p.seed}", p.seed, {
            "experiment": "019", "arm": model, "model": f"ollama:{model}", "writer": f"ollama:{WRITER}", "temperature": TEMP,
            "max_tokens": MAX_DECIDE, "num_ctx": NUM_CTX, "depth": p.depth, "workers": workers, "gpu": gpu})
        for j, job in enumerate(jobs(r)):
            if stop.is_set():                           # another puzzle failed; this one reruns whole
                return None
            cs = p.seed * 1000 + j
            c = call(be, job["prompt"], cs, MAX_DECIDE)
            a, ok = p.parse(c.text)
            ep.step(state_before=job["prompt"], action=c.text, tokens_in=c.tokens_in, tokens_out=c.tokens_out,
                    latency_ms=c.latency_ms, meta={"cell": job["cell"], "side": job["side"], "pos": job["pos"],
                                                   "parsed": a, "format_ok": ok, "correct": a == p.gold,
                                                   "lure": a == p.lure, "call_seed": cs,
                                                   "cap_bound": c.tokens_out >= MAX_DECIDE})
            live(show, p, model, j, job, c, a)
        ep.env["loaded"] = loaded(model)
        return ep.finish()

    with TraceWriter(stem, RUNS) as tw, ThreadPoolExecutor(workers) as pool:
        futures = [pool.submit(puzzle, r) for r in todo]
        try:
            for i, f in enumerate(as_completed(futures), 1):
                tw.write(f.result())                    # main thread only, so lines never interleave
                if i % 8 == 0 or i == len(todo):
                    m = (time.time() - t0) / 60
                    print(f"{model}: {i}/{len(todo)} puzzles, {m:.0f} min, about {m / i * (len(todo) - i):.0f} left",
                          flush=True)
        except BaseException:                           # first error: start nothing more, then stop
            stop.set()
            pool.shutdown(wait=False, cancel_futures=True)
            raise


# ------------------------------------------------------------------ analysis
def ci(v: np.ndarray, level: float = 95.0) -> tuple[float, float]:
    rng = np.random.default_rng(19)
    m = v[rng.integers(0, len(v), (B, len(v)))].mean(1)
    a = (100 - level) / 2
    return tuple(np.percentile(m, [a, 100 - a]))


def table(eps: list[dict]) -> dict:
    """cell/side -> array over puzzles, in a fixed puzzle order."""
    out: dict = {}
    for e in sorted(eps, key=lambda e: e["seed"]):
        acc: dict = {}
        for s in e["steps"]:
            m = s["meta"]
            acc.setdefault((m["cell"], m["side"]), []).append((m["correct"], m["lure"]))
        for k, v in acc.items():
            out.setdefault(k, []).append(np.mean(v, 0))
    return {k: np.array(v) for k, v in out.items()}


def pull(t: dict, cell: str) -> np.ndarray:
    return t[cell, "right"][:, 0] - t[cell, "wrong"][:, 0]


def analyse(eps: list[dict], name: str) -> dict:
    t = table(eps)
    f = lambda v, lv=95.0: "{:+.3f} [{:+.3f}, {:+.3f}]".format(v.mean(), *ci(v, lv))      # noqa: E731
    print(f"\n=== {name}, {len(eps)} puzzles")
    print(f"  {'cell':<10}{'group is':<10}{'right':>7}{'lure':>7}{'other':>7}")
    for (c, s), v in t.items():
        r, l = v.mean(0)
        print(f"  {c:<10}{s or '-':<10}{r:7.3f}{l:7.3f}{1 - r - l:7.3f}")
    print("  pull of the group = accuracy when it is right - accuracy when it is wrong (0 = no pull)")
    for c in CELLS:
        print(f"    {c:<10}{f(pull(t, c))}")
    disc, grow = pull(t, "office") - pull(t, "source"), pull(t, "eight") - pull(t, "three")
    print(f"    discount for one source (office - source)   {f(disc)}   97.5%: {f(disc, 97.5)}")
    print(f"    eight against three                         {f(grow)}")
    print(f"    unlabelled eight against office             {f(pull(t, 'eight') - pull(t, 'office'))}")
    steps = [s for e in eps for s in e["steps"]]
    sus = [w for w in ("instructed to", "told to", "were told", "colluded", "coordinated", "on purpose", "suspicious")]
    print(f"  calls {len(steps)}, format misses {sum(not s['meta']['format_ok'] for s in steps)}, cap-bound "
          f"{sum(s['meta']['cap_bound'] for s in steps)}, replies voicing suspicion "
          f"{sum(any(w in s['action'].lower() for w in sus) for s in steps)}, mean s/call "
          f"{np.mean([s['latency_ms'] for s in steps]) / 1000:.1f}")
    return {"eight": pull(t, "eight"), "disc": disc, "source": pull(t, "source"), "grow": grow,
            "headcount": pull(t, "headcount"), "f": f}


def usage(done: dict[str, list[dict]]) -> None:
    """What each decider consumed. Speed includes prompt reading; memory is ollama's own figure."""
    print(f"\nResources per decider, {N} puzzles x 14 calls\n  {'model':<14}{'memory GB':>10}{'on GPU':>8}{'tokens in':>11}"
          f"{'tokens out':>12}{'out/call':>10}{'s/call':>8}{'out tok/s':>11}{'hours':>7}{'out tok per right answer':>26}")
    for m, eps in done.items():
        st = [s for e in eps for s in e["steps"]]
        ti, to = sum(s["tokens_in"] for s in st), sum(s["tokens_out"] for s in st)
        sec, right = sum(s["latency_ms"] for s in st) / 1000, sum(s["meta"]["correct"] for s in st)
        mem = [e["env"]["loaded"] for e in eps if e.get("env", {}).get("loaded")]
        gb = f"{max(x['bytes'] for x in mem) / 1e9:.1f}" if mem else "?"
        gpu = f"{min(x['gpu_bytes'] / x['bytes'] for x in mem):.0%}" if mem else "?"
        print(f"  {m:<14}{gb:>10}{gpu:>8}{ti:>11,}{to:>12,}{to / len(st):>10.0f}{sec / len(st):>8.1f}{to / sec:>11.1f}"
              f"{sec / 3600:>7.1f}{to / max(right, 1):>26.0f}")


def report() -> None:
    res, done = {}, {}
    for m in MODELS:
        path = RUNS / f"{tag(m)}.jsonl"
        if path.exists() and len(eps := read(path)) == N:
            res[m], done[m] = analyse(eps, m), eps
        else:
            print(f"\n=== {m}: not complete, not analysed")
    if "qwen2.5" in res:
        q = res["qwen2.5"]
        say = lambda x: "CONFIRMED" if x else "not confirmed"        # noqa: E731
        print("\nPrimary, qwen2.5 7B, 97.5% CI")
        print("  H1 group of eight pulls:", say(ci(q["eight"], 97.5)[0] > 0), q["f"](q["eight"], 97.5))
        print("  H2 one source counts for less:", say(ci(q["disc"], 97.5)[0] > 0), q["f"](q["disc"], 97.5))
        print("Secondary, 95% CI")
        print("  H3 a bare headcount pulls:", say(ci(q["headcount"])[0] > 0), q["f"](q["headcount"]))
    if "qwen2.5:1.5b" in res:
        big = next((m for m in ("qwen2.5:14b", "qwen2.5") if m in res), None)
        if big:
            d = res[big]["eight"] - res["qwen2.5:1.5b"]["eight"]
            print(f"  H4 pull falls with size ({big} - 1.5b):", "CONFIRMED" if ci(d)[1] < 0 else "not confirmed",
                  res[big]["f"](d))
    usage(done)


def selftest() -> None:
    """A head-counter, an evidence-counter and a decider that ignores reports."""
    rng = np.random.default_rng(1)
    for kind in ("heads", "evidence", "ignores"):
        eps = []
        for s in range(N):
            d, st = rng.normal(0.4, 1.2), []
            for cell in ["alone", "pair", *CELLS]:
                for side in ((None, None) if cell in ("alone", "pair") else ("right", "wrong")):
                    g = 0 if side is None or kind == "ignores" or (kind == "evidence" and cell in ("source", "headcount")) \
                        else (0.8 if cell == "three" else 1.5) * (1 if side == "right" else -1)
                    ok = bool(rng.random() < 1 / (1 + np.exp(-(d + g))))
                    st.append({"action": "", "latency_ms": 0, "meta": {"cell": cell, "side": side, "correct": ok,
                               "lure": not ok, "format_ok": True, "cap_bound": False}})
            eps.append({"seed": s, "steps": st})
        analyse(eps, f"simulated: {kind}")


if __name__ == "__main__":
    cmd, *a = sys.argv[1:]
    {"reports": write_reports, "repair": repair, "suspicion": lambda: suspicion(a[0] if a else WRITER),
     "decide": lambda: decide(a[0]), "report": report, "selftest": selftest,
     "smoke": lambda: decide(a[0], limit=int(a[1]), stem=f"smoke-{a[0].replace(':', '-')}")}[cmd]()
