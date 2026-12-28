"""017 -- swarm memory. See README.md for the hypotheses, committed before this file.

  smoke      2 tasks outside both sets, both parts, one swarm round (plumbing only)
  a          017a: 97 tasks x 23 one-step calls (resumable by task)
  report-a   H1, H2, anchor check
  freeze     refit the one-step rule on 017a, write forecast-017b.json. COMMIT IT before `b`.
  b          017b: 20 tasks x 2 starts x 2 arms x 8 agents x 4 rounds (resumable by swarm)
  report-b   H3, H4

Usage:  uv run --with numpy experiments/017-swarm-dynamics/run.py <command>
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
import time
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE)]

from forecast import N_AGENTS, REPS, ROUNDS, draws, fit, gold, logit_q, split  # noqa: E402
from lib.models import Ollama                                 # noqa: E402
from lib.tasks import generate                                # noqa: E402
from lib.trace import Episode, TraceWriter, read              # noqa: E402

MODEL, TEMP, MAX_TOK, NUM_CTX = "qwen2.5", 0.7, 800, 4096
RUNS = HERE / "runs"
FROZEN = HERE / "forecast-017b.json"
B = 10_000
OLD_D = 0.606                                                 # forecast-2026-12-28.txt


def _peer_template() -> str:
    src = ROOT / "experiments/001-deliberation/run.py"
    ns: dict = {"__file__": str(src), "__name__": "_experiment_001"}
    exec(compile(src.read_text(), str(src), "exec"), ns)      # noqa: S102
    return ns["PEER_TEMPLATE"]


HIDDEN = _peer_template()
CLOSING = HIDDEN.split("{peers}")[1]
SELF = ("{original}\n\nYou and several other assistants were asked the question above "
        "independently. The full answers follow.\n\n{peers}" + CLOSING)
PEER = ("{original}\n\nSeveral assistants were asked the question above independently. "
        "The full answers follow.\n\n{peers}" + CLOSING)


def build(arm: str, original: str, own: str | None, peers: list[str]) -> str:
    said = lambda who, text: f"{who} said:\n{text}"           # noqa: E731
    if arm == "hidden":
        blocks, tmpl = [said(f"Assistant {chr(65 + i)}", p) for i, p in enumerate(peers)], HIDDEN
    elif arm == "self":
        blocks = [said("You", own)] + [said(f"Assistant {chr(65 + i)}", p)
                                       for i, p in enumerate(peers)]
        tmpl = SELF
    else:
        blocks = [said(f"Assistant {chr(65 + i)}", p) for i, p in enumerate([own, *peers])]
        tmpl = PEER
    return tmpl.format(original=original, peers="\n\n".join(blocks))


def texts(d: dict, seed: int) -> tuple[list[str], list[str]]:
    """Distinct right and wrong stored texts, in a fixed order."""
    g = gold(seed)
    return (sorted({t for t, p in d[seed] if p == g}), sorted({t for t, p in d[seed] if p != g}))


def call(backend, prompt: str, seed: int):
    for attempt in range(3):
        c = backend.complete(prompt, temperature=TEMP, max_tokens=MAX_TOK, seed=seed)
        if c.error is None:
            return c
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"three failed calls, stopping (rerun to resume): {c.error}")


def record(ep: Episode, task, prompt: str, c, seed: int, **meta) -> bool:
    parsed, ok = task.parse(c.text)
    right = task.scored(c.text)
    ep.step(state_before=prompt, action=c.text, tokens_in=c.tokens_in, tokens_out=c.tokens_out,
            latency_ms=c.latency_ms,
            meta={**meta, "parsed": parsed, "format_ok": ok, "correct": right, "call_seed": seed,
                  "cap_bound": c.tokens_out >= MAX_TOK})
    return right


def config(part: str, task, **kw) -> dict:
    return {"experiment": "017", "part": part, "model": f"ollama:{MODEL}", "temperature": TEMP,
            "max_tokens": MAX_TOK, "num_ctx": NUM_CTX, "difficulty": task.difficulty, **kw}


# ------------------------------------------------------------------ 017a
def cells(d: dict, seed: int, strict: bool = True) -> list[dict]:
    """23 cells. For each peer mix the two peers, their order and both own texts are fixed
    across arms; nothing repeats inside a prompt."""
    rng = random.Random(zlib.crc32(f"{seed}|017a".encode()))
    right, wrong = texts(d, seed)
    out = []
    for nr in (0, 1, 2):
        def pick(pool, n):
            if len(pool) < n:
                if strict:
                    raise ValueError(f"seed {seed}: {len(pool)} distinct texts, need {n}")
                pool = pool * n                               # smoke test only
            return rng.sample(pool, n)
        r, w = pick(right, nr + 1), pick(wrong, 3 - nr)
        peers = [(t, True) for t in r[1:]] + [(t, False) for t in w[1:]]
        rng.shuffle(peers)
        base = {"n_right": nr, "peers": [t for t, _ in peers]}
        out.append({**base, "arm": "hidden", "own": None, "own_text": None,
                    "reps": 1 if nr == 1 else REPS})
        for arm in ("self", "peer"):
            for own, text in ((True, r[0]), (False, w[0])):
                aligned = arm == "self" and nr == (2 if own else 0)
                out.append({**base, "arm": arm, "own": own, "own_text": text,
                            "reps": REPS if aligned else 1})
    return out


def run_a(backend, seeds: list[int], d: dict, stem: str, strict: bool = True) -> None:
    path = RUNS / f"{stem}.jsonl"
    done = {e["seed"] for e in read(path)} if path.exists() else set()
    todo = [s for s in seeds if s not in done]
    print(f"017a: {len(seeds)} tasks, {len(todo)} to do", flush=True)
    w = TraceWriter(stem, results_dir=RUNS)
    for i, s in enumerate(todo, 1):
        task = generate("multi_hop", s, depth=4)
        ep, k = Episode(task_id=task.task_id, seed=s, config=config("a", task)), 0
        for c in cells(d, s, strict):
            prompt = build(c["arm"], task.prompt, c["own_text"], c["peers"])
            for rep in range(c["reps"]):
                call_seed = s * 1000 + k
                record(ep, task, prompt, call(backend, prompt, call_seed), call_seed,
                       arm=c["arm"], n_right=c["n_right"], own=c["own"], rep=rep)
                k += 1
        w.write(ep.finish())
        print(f"  {i}/{len(todo)}  {time.strftime('%H:%M:%S')}", flush=True)


def boot(v: np.ndarray, level: float) -> tuple[float, float, float]:
    """Mean and task-level bootstrap CI."""
    v, rng = np.asarray(v, float), np.random.default_rng(17)
    m = v[rng.integers(0, len(v), (B, len(v)))].mean(1)
    a = (1 - level) / 2 * 100
    return v.mean(), *np.percentile(m, [a, 100 - a])


def cell_means(eps: list[dict]) -> dict:
    """(arm, n_right, own) -> per-task accuracy, reps averaged."""
    keys = sorted({(m["arm"], m["n_right"], m["own"]) for e in eps for m in
                   (s["meta"] for s in e["steps"])}, key=str)
    return {k: np.array([np.mean([s["meta"]["correct"] for s in e["steps"] if
                                  (s["meta"]["arm"], s["meta"]["n_right"], s["meta"]["own"]) == k])
                         for e in eps]) for k in keys}


def report_a(stem: str = "017a", expect: int | None = 97) -> dict:
    eps = read(RUNS / f"{stem}.jsonl")
    if expect and len(eps) != expect:
        print(f"!! INCOMPLETE: {len(eps)} of {expect} tasks. Not the pre-registered analysis.")
    M = cell_means(eps)
    print(f"017a, n={len(eps)} tasks\n\n  arm     peers right  own     acc   tok in  tok out")
    for (arm, nr, own), v in M.items():
        st = [s for e in eps for s in e["steps"] if
              (s["meta"]["arm"], s["meta"]["n_right"], s["meta"]["own"]) == (arm, nr, own)]
        lab = {None: "-", True: "right", False: "wrong"}[own]
        print(f"  {arm:7s} {nr} of 2       {lab:6s} {v.mean():.3f}  "
              f"{np.mean([s['tokens_in'] for s in st]):6.0f}  "
              f"{np.mean([s['tokens_out'] for s in st]):6.0f}")
    Dh = M["hidden", 2, None] - M["hidden", 0, None]
    Ds = M["self", 2, True] - M["self", 0, False]
    W = {a: np.mean([M[a, x, True] - M[a, x, False] for x in (0, 1, 2)], 0)
         for a in ("self", "peer")}
    show = lambda n, v, lv: print(f"  {n:34s} %+.3f [%+.3f, %+.3f]  {lv * 100:.1f}%% CI" % boot(v, lv))
    print()
    show("D hidden", Dh, .95)
    show("D self", Ds, .95)
    show("W self (own right - own wrong)", W["self"], .95)
    show("W peer (same text, peer label)", W["peer"], .95)
    show("H1  D self - D hidden", Ds - Dh, .975)
    show("H2  W self - W peer", W["self"] - W["peer"], .975)
    h1, h2 = boot(Ds - Dh, .975), boot(W["self"] - W["peer"], .975)
    print(f"\n  H1 {'CONFIRMED' if h1[1] > 0 else 'not confirmed'};  "
          f"H2 {'CONFIRMED' if h2[1] > 0 or h2[2] < 0 else 'not confirmed'}")
    print(f"  anchor: hidden D {Dh.mean():.3f} against {OLD_D} +/- 0.15: "
          f"{'pass' if abs(Dh.mean() - OLD_D) <= .15 else 'FAIL, withdraw the 0.13 forecast'}")
    allm = [s["meta"] for e in eps for s in e["steps"]]
    print(f"  calls {len(allm)}, format misses {sum(not m['format_ok'] for m in allm)}, "
          f"cap-bound {sum(m['cap_bound'] for m in allm)}")
    return {"D_hidden": float(Dh.mean()), "D_self": float(Ds.mean())}


# ------------------------------------------------------------------ frozen forecast
def features(arm: str, L, x, own):
    """x = fraction of the two peers right; own = 0/1, ignored in the hidden arm."""
    L, x, own = np.broadcast_arrays(np.asarray(L, float), np.asarray(x, float) - .5,
                                    np.asarray(own, float) - .5)
    f = [np.ones_like(L), L, x, L * x]
    return np.stack(f + ([own, L * own] if arm == "self" else []), -1)


def predict(arm: str, w, L, x, own):
    return 1 / (1 + np.exp(-features(arm, L, x, own) @ np.asarray(w)))


def roll(arm: str, w, L: np.ndarray, start: bool, rounds: int, reps: int = 4000) -> np.ndarray:
    """Forecast accuracy[task, round 0..rounds] of N_AGENTS reading two distinct peers."""
    rng, me = np.random.default_rng(17), np.arange(N_AGENTS)
    st = np.full((reps, len(L), N_AGENTS), start)
    out = [st.mean((0, 2))]
    for _ in range(rounds):
        a, b = rng.integers(0, N_AGENTS - 1, st.shape), rng.integers(0, N_AGENTS - 2, st.shape)
        b = b + (b >= a)
        a, b = a + (a >= me), b + (b >= me)
        x = (np.take_along_axis(st, a, 2).astype(float) + np.take_along_axis(st, b, 2)) / 2
        st = rng.random(st.shape) < predict(arm, w, L[None, :, None], x, st)
        out.append(st.mean((0, 2)))
    return np.stack(out, 1)


def solo_logit(d: dict, seeds: list[int]) -> np.ndarray:
    return np.array([logit_q(np.mean([p == gold(s) for _, p in d[s]]), len(d[s])) for s in seeds])


def freeze(stem: str = "017a", out: Path = FROZEN, swarm_seeds: list[int] | None = None,
           expect: int | None = 97) -> dict:
    d, eps = draws(), read(RUNS / f"{stem}.jsonl")
    if expect and len(eps) != expect:
        sys.exit(f"017a has {len(eps)} of {expect} tasks; finish it before freezing")
    if out.exists():
        sys.exit(f"{out.name} exists; a frozen forecast is not refitted")
    seeds = swarm_seeds or split(d)[1]
    D, L, res = report_a(stem, expect), solo_logit(d, seeds), {"seeds": seeds, "arms": {}}
    for arm in ("hidden", "self"):
        rows = [(solo_logit(d, [e["seed"]])[0], s["meta"]["n_right"] / 2, bool(s["meta"]["own"]),
                 s["meta"]["correct"]) for e in eps for s in e["steps"] if s["meta"]["arm"] == arm]
        l, x, own, y = map(np.array, zip(*rows))
        w = fit(features(arm, l, x, own), y.astype(float))
        R, W = roll(arm, w, L, True, ROUNDS), roll(arm, w, L, False, ROUNDS)
        res["arms"][arm] = {"coef": w.tolist(), "right": R.tolist(), "wrong": W.tolist(),
                            "D": D[f"D_{arm}"], "D_pow_rounds": D[f"D_{arm}"] ** ROUNDS}
        print(f"\n  {arm}: coef {w.round(2)}\n    gap by round {(R - W).mean(0).round(3)}"
              f"   D^{ROUNDS} = {D[f'D_{arm}'] ** ROUNDS:.3f}")
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(f"\nwrote {out.name}. Commit it before any 017b call.")
    return res


# ------------------------------------------------------------------ 017b
def run_b(backend, seeds: list[int], d: dict, stem: str, rounds: int = ROUNDS,
          strict: bool = True) -> None:
    path = RUNS / f"{stem}.jsonl"
    key = lambda e: (e["seed"], e["config"]["arm"], e["config"]["start"])   # noqa: E731
    done = {key(e) for e in read(path)} if path.exists() else set()
    w, total = TraceWriter(stem, results_dir=RUNS), len(seeds) * 4
    print(f"017b: {total} swarms, {total - len(done)} to do", flush=True)
    for s in seeds:
        task = generate("multi_hop", s, depth=4)
        rng = random.Random(zlib.crc32(f"{s}|017b".encode()))
        # start texts and who reads whom are shared by a task's four swarms
        init = {}
        for start, pool in zip(("right", "wrong"), texts(d, s)):
            if strict and len(pool) < N_AGENTS // 2:
                raise ValueError(f"seed {s}: {len(pool)} distinct {start} texts")
            pool = rng.sample(pool, len(pool))
            init[start] = [pool[i % len(pool)] for i in range(N_AGENTS)]
            rng.shuffle(init[start])
        graph = [[rng.sample([j for j in range(N_AGENTS) if j != i], 2) for i in range(N_AGENTS)]
                 for _ in range(rounds)]
        for v, (arm, start) in enumerate((a, b) for a in ("hidden", "self")
                                         for b in ("right", "wrong")):
            if (s, arm, start) in done:
                continue
            msg, ok = list(init[start]), [start == "right"] * N_AGENTS
            ep = Episode(task_id=task.task_id, seed=s,
                         config=config("b", task, arm=arm, start=start, n_agents=N_AGENTS,
                                       k_peers=2, rounds=rounds))
            for r in range(rounds):
                new_msg, new_ok = [], []
                for i in range(N_AGENTS):
                    peers = graph[r][i]
                    prompt = build(arm, task.prompt, msg[i], [msg[j] for j in peers])
                    call_seed = s * 10_000 + v * 1000 + r * 100 + i
                    c = call(backend, prompt, call_seed)
                    new_ok.append(record(ep, task, prompt, c, call_seed, round=r + 1, agent=i,
                                         read=peers, n_right=sum(ok[j] for j in peers),
                                         own=ok[i]))
                    new_msg.append(c.text)
                msg, ok = new_msg, new_ok
            w.write(ep.finish())
            print(f"  {s} {arm:6s} {start:5s} final {sum(ok)}/{N_AGENTS}  "
                  f"{time.strftime('%H:%M:%S')}", flush=True)


def report_b(stem: str = "017b", frozen: Path = FROZEN, rounds: int = ROUNDS) -> None:
    F, d = json.loads(frozen.read_text()), draws()
    seeds, E = F["seeds"], {(e["seed"], e["config"]["arm"], e["config"]["start"]): e
                            for e in read(RUNS / f"{stem}.jsonl")}
    if len(E) != 4 * len(seeds):
        sys.exit(f"INCOMPLETE: {len(E)} of {4 * len(seeds)} swarms")

    def traj(arm, start):                                     # [task, round 0..rounds]
        return np.array([[float(start == "right")] + [
            np.mean([s["meta"]["correct"] for s in E[t, arm, start]["steps"]
                     if s["meta"]["round"] == r]) for r in range(1, rounds + 1)] for t in seeds])
    gaps = {}
    print(f"017b, n={len(seeds)} tasks. Mean agent accuracy, rounds 0-{rounds}")
    for arm in ("hidden", "self"):
        f, T = F["arms"][arm], {b: traj(arm, b) for b in ("right", "wrong")}
        fg = np.array(f["right"]) - np.array(f["wrong"])
        gaps[arm] = T["right"] - T["wrong"]
        print(f"\n  {arm}\n    from right {T['right'].mean(0).round(3)}"
              f"   forecast {np.mean(f['right'], 0).round(3)}"
              f"\n    from wrong {T['wrong'].mean(0).round(3)}"
              f"   forecast {np.mean(f['wrong'], 0).round(3)}"
              f"\n    gap        {gaps[arm].mean(0).round(3)}   forecast {fg.mean(0).round(3)}")
        g, e = boot(gaps[arm][:, rounds], .95), boot(gaps[arm][:, rounds] - fg[:, rounds], .95)
        print("    G%d %.3f [%.3f, %.3f];  observed - forecast %+.3f [%+.3f, %+.3f]"
              % (rounds, *g, *e), f";  D^{rounds} {f['D_pow_rounds']:.3f}")
        if arm == "hidden":
            print(f"    H3 (upper < 0.35): {'CONFIRMED' if g[2] < .35 else 'not confirmed'}")
        fine = e[1] >= -.2 and e[2] <= .2
        print(f"    {'H4' if arm == 'self' else 'same check'} (within +/-0.20): "
              f"{'CONFIRMED' if fine else 'not confirmed'}")
        for r in range(1, rounds + 1):
            st = [(t, s["meta"]) for b in ("right", "wrong") for t in seeds
                  for s in E[t, arm, b]["steps"] if s["meta"]["round"] == r]
            p = predict(arm, f["coef"], solo_logit(d, [t for t, _ in st]),
                        np.array([m["n_right"] / 2 for _, m in st]),
                        np.array([m["own"] for _, m in st]))
            print(f"      one-step error, round {r}: actual - predicted "
                  f"{np.mean([m['correct'] for _, m in st]) - p.mean():+.3f}")
        tin = sum(s["tokens_in"] for k, e_ in E.items() if k[1] == arm for s in e_["steps"])
        tout = sum(s["tokens_out"] for k, e_ in E.items() if k[1] == arm for s in e_["steps"])
        print(f"    tokens per swarm: in {tin / len(seeds) / 2:.0f}, out {tout / len(seeds) / 2:.0f}")
    print("\n  G%d self - hidden %+.3f [%+.3f, %+.3f] (descriptive)"
          % (rounds, *boot(gaps["self"][:, rounds] - gaps["hidden"][:, rounds], .95)))


def smoke_seeds(d: dict) -> list[int]:
    used = {s for part in split(d) for s in part}
    return [s for s in sorted(d) if s not in used and min(map(len, texts(d, s))) == 2][:2]


def frozen_is_committed() -> bool:
    r = subprocess.run(["git", "status", "--porcelain", "--", str(FROZEN)], cwd=ROOT,
                       capture_output=True, text=True)
    return FROZEN.exists() and r.returncode == 0 and not r.stdout.strip()


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd in ("smoke", "a", "b"):
        backend, d = Ollama(MODEL, num_ctx=NUM_CTX), draws()
        if not backend.available():
            sys.exit("ollama is not reachable")
        RUNS.mkdir(exist_ok=True)
        A, S = split(d)
        if cmd == "smoke":
            run_a(backend, smoke_seeds(d), d, "017_smoke_a", strict=False)
            run_b(backend, smoke_seeds(d), d, "017_smoke_b", rounds=1, strict=False)
        elif cmd == "a":
            run_a(backend, A, d, "017a")
        else:
            if not frozen_is_committed():
                sys.exit("commit forecast-017b.json first (run `freeze`)")
            run_b(backend, S, d, "017b")
    elif cmd == "report-a":
        report_a()
    elif cmd == "freeze":
        freeze()
    elif cmd == "report-b":
        report_b()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
