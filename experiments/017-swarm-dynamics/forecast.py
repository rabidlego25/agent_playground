"""017 -- pre-registration arithmetic: task split, old-kernel forecast, power. Zero calls.

  kernel    logit P(correct next) = a + b*L + J*(x - .5) + g*L*(x - .5), fitted on the 1,112
            stored revisions of 008 + 009. x = fraction of shown peers that are correct;
            L = smoothed logit of the task's solo accuracy.
  forecast  iterate the kernel as N=8 agents reading k=2 random peers per round, from an
            all-right and an all-wrong start, on the 20 tasks 017b will use.

Usage:  uv run --with numpy experiments/017-swarm-dynamics/forecast.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from lib.tasks import multi_hop                               # noqa: E402
from lib.trace import read                                    # noqa: E402

EXP = ROOT / "experiments"
N_AGENTS, K_PEERS, ROUNDS, N_SWARM = 8, 2, 4, 20
REPS = 3          # calls per task in the four cells H1 rests on; one call elsewhere
RNG = np.random.default_rng(17)


def low(x) -> str:
    return (x or "").lower()


def gold(seed: int) -> str:
    return low(multi_hop(seed, depth=4, distractors=6, above=2).answer)


def draws() -> dict[int, list[tuple[str, str]]]:
    """seed -> 15 stored solo draws (text, parsed): 004's seven, then 006's eight."""
    out: dict[int, list[tuple[str, str]]] = {}
    for f in ("004-prompt-ceiling/runs/004_samples.jsonl",
              "006-ensemble-asymptote/runs/006_samples_ext.jsonl"):
        for e in read(EXP / f):
            out.setdefault(e["seed"], []).extend(
                (s["action"], low(s["meta"]["parsed"])) for s in e["steps"])
    return out


def split(d: dict) -> tuple[list[int], list[int]]:
    """(017a tasks, 017b tasks), disjoint. 017a needs 3 distinct right and 3 distinct wrong
    texts; 017b needs 4 of each, so that eight agents use no text more than twice."""
    def distinct(s: int) -> int:
        right = {t for t, p in d[s] if p == gold(s)}
        wrong = {t for t, p in d[s] if p != gold(s)}
        return min(len(right), len(wrong))
    swarm = sorted(random.Random(17).sample(sorted(s for s in d if distinct(s) >= 4), N_SWARM))
    return sorted(s for s in d if distinct(s) >= 3 and s not in swarm), swarm


def logit_q(q: float, n: int) -> float:
    return float(np.log((q * n + .5) / (n - q * n + .5)))


def fit(M: np.ndarray, y: np.ndarray, ridge: float = 1e-3) -> np.ndarray:
    w = np.zeros(M.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-M @ w))
        H = M.T @ (M * (p * (1 - p))[:, None]) + ridge * np.eye(len(w))
        w += np.linalg.solve(H, M.T @ (y - p) - ridge * w)
    return w


def prob(w, L, x, own=0.0):
    return 1 / (1 + np.exp(-(w[0] + w[1] * L + (w[2] + w[3] * L) * (x - .5) + own)))


def swarm(w, L, start: bool, reps: int, S: float = 0.0) -> np.ndarray:
    """accuracy[rep, task, round]. S is the logit weight of the agent's own shown answer."""
    st = np.full((reps, len(L), N_AGENTS), start)
    out = [st.mean(2)]
    me = np.arange(N_AGENTS)
    for _ in range(ROUNDS):
        a = RNG.integers(0, N_AGENTS - 1, st.shape)            # two distinct peers, not self
        b = RNG.integers(0, N_AGENTS - 2, st.shape)
        b = b + (b >= a)
        a, b = a + (a >= me), b + (b >= me)
        x = (np.take_along_axis(st, a, 2) + np.take_along_axis(st, b, 2).astype(float)) / 2
        st = RNG.random(st.shape) < prob(w, L[None, :, None], x, S * (st - .5))
        out.append(st.mean(2))
    return np.stack(out, 2)


def main() -> None:
    d = draws()
    A, Bt = split(d)
    q = {s: np.mean([p == gold(s) for _, p in v]) for s, v in d.items()}
    print(f"017a: {len(A)} tasks, solo {np.mean([q[s] for s in A]):.3f}")
    print(f"017b: {len(Bt)} tasks, solo {np.mean([q[s] for s in Bt]):.3f}, seeds {Bt}")

    ev, ep, tok = [], [], []
    for exp, conds in (("008-competence-gap/runs/008_delib_", ("P100", "P80", "P65", "P40", "P15")),
                       ("009-panel-composition/runs/009_delib_", ("U33", "S33", "S67"))):
        for c in conds:
            for e in read(EXP / f"{exp}{c}.jsonl"):
                s, st = e["seed"], e["steps"][0]
                g, peers = gold(s), [low(p) for p in st["meta"]["peer_parsed"]]
                # difficulty from 006's draws only: 008/009 drew subject and peers from 004's
                L = logit_q(np.mean([p == g for _, p in d[s][7:]]), 8)
                x = np.mean([p == g for p in peers]) - .5
                ev.append((s, 1, L, x, L * x, low(st["meta"]["parsed"]) == g))
                if exp.startswith("008"):
                    ep.append(st["latency_ms"] / 1000)
                    tok.append((st["tokens_in"], st["tokens_out"]))
    ev = np.array(ev, float)
    w = fit(ev[:, 1:5], ev[:, 5])
    seeds = np.unique(ev[:, 0])
    by = {s: ev[ev[:, 0] == s] for s in seeds}
    W = []
    for _ in range(300):
        r = np.vstack([by[s] for s in RNG.choice(seeds, len(seeds))])
        W.append(fit(r[:, 1:5], r[:, 5]))
    print(f"\nkernel, {len(ev)} events: a, b, J, g = {w.round(2)}; two-peer call mean "
          f"{np.mean(ep):.1f} s, tokens in/out {np.mean(tok, 0).round(0)}")

    L = np.array([logit_q(q[s], 15) for s in Bt])
    La = np.array([logit_q(q[s], 15) for s in A])
    print(f"\none-step D = P(correct | all shown right) - P(correct | all shown wrong), hidden, "
          f"017a tasks: {np.mean(prob(w, La, 1.) - prob(w, La, 0.)):.3f}")
    print("\nforecast on 017b's tasks: gap between starts, rounds 1-4 "
          "[round-4 range over 95% of simulated 20-task runs]")
    for tag, m, S in (("fitted kernel, own answer hidden", 1, 0), ("J x2 (near lock-in)", 2, 0),
                      ("fitted + own answer worth one peer", 1, w[2] / 2),
                      ("fitted + own answer worth two peers", 1, w[2])):
        v = w.copy()
        v[2:] *= m
        gap = swarm(v, L, True, 2000, S) - swarm(v, L, False, 2000, S)
        g4 = gap[:, :, 4].mean(1)
        # half-width of a task-level 95% CI, as the real analysis would compute it
        hw = 1.96 * np.mean(gap[:, :, 4].std(1, ddof=1)) / np.sqrt(len(Bt))
        D = np.mean(prob(v, L, 1., S / 2) - prob(v, L, 0., -S / 2))
        print(f"  {tag:36s} D={D:.2f}  {gap.mean((0, 1))[1:].round(2)}  "
              f"[{np.percentile(g4, 2.5):.2f}, {np.percentile(g4, 97.5):.2f}]  CI half-width {hw:.2f}"
              f"  P(CI upper < 0.35)={np.mean(g4 + hw < .35):.2f}")
    g = [(swarm(v, L, True, 40) - swarm(v, L, False, 40))[:, :, 4].mean() for v in W]
    print(f"  kernel uncertainty on the hidden round-4 gap: 95% {np.percentile(g, [2.5, 97.5]).round(2)}")

    # 017a power: per-task contrasts from the fitted kernel plus an own-answer term
    print("\n017a detectable effect at 80% power, 97.5% CIs (independent Bernoulli calls)")
    p1, p0 = prob(w, La, 1.), prob(w, La, 0.)
    sd1 = np.sqrt(np.mean(2 * (p1 * (1 - p1) + p0 * (1 - p0)) / REPS))
    pbar = np.mean([prob(w, La, x) * (1 - prob(w, La, x)) for x in (0., .5, 1.)])
    sd2 = np.sqrt(4 * pbar / 3)
    for name, sd in (("H1  D_self - D_hidden", sd1), ("H2  weight_self - weight_peer", sd2)):
        print(f"  {name:32s} {(2.24 + .84) * sd / np.sqrt(len(A)):.2f}")
    print(f"\ncalls: 017a {len(A) * (15 + 4 * (REPS - 1))}, 017b {len(Bt) * 2 * 2 * N_AGENTS * ROUNDS}")


if __name__ == "__main__":
    main()
