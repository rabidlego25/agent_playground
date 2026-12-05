# 014 — Does the repeat penalty's effect flip sign as the chain gets longer?

Started 2026-12-05. Pre-registered before any call; result appended below.

## Question

013 found that ollama's `repeat_penalty 1.1`, dropped silently by the 0.40.19 upgrade, is worth
~+0.13 to qwen2.5 on `multi_hop` depth 4 at temperature 0.7, and that nearly all of it comes
from removing **one-rung overshoots** (held-out: 83 → 43 of 240 draws; 5000–5029: all 18
removed errors were +1). See `notes/2026-12-04-ollama-repeat-penalty.md`.

If the mechanism is that the penalty makes *yet another* "X reports to Y" line less likely, it
should also cut long chains short. That predicts the effect **changes sign with depth**:
helps at depth 4, where the error is walking too far, and hurts at depth 12–16, where the
chain must be listed in full and the penalty, now spanning several repeated lines inside its
64-token window, pushes the model to stop **early**.

Why it is worth a run: if a sampler default acts as an implicit step limit, it matters for
any long enumerate-then-act loop, not just this task. If it does not, the penalty is a fix for
one error on one task and the line closes.

## Prior work

- The repetition penalty as used by llama.cpp/ollama is Keskar et al. 2019 (CTRL,
  arXiv:1909.05858), introduced to stop degenerate repetition in open-ended generation.
- A 2026-12-04 search found no paper on decode-time repetition penalty versus chain-of-thought
  or multi-step accuracy. The two closest hits, arXiv:2504.20131 and arXiv:2309.03883, were
  **not read**, so novelty is **unverified**.
- Not searched: whether "repetition penalty hurts long lists / structured output" is common
  practitioner knowledge. It may well be; if so this is a measurement of a known effect.

## Method

- qwen2.5 7B, ollama 0.40.19, **temperature 0** (greedy: removes sampling noise, so each
  task gives one deterministic answer per arm), bare prompt, `max_tokens 800` (400 could cap
  a depth-16 chain and fake an early stop; cap-bound draws are reported).
- Depths **2, 4, 8, 12, 16**; `distractors 6`, `above 2` (defaults). **50 tasks per depth,
  seeds 9100–9149** (held-out block; 013 used 9000–9079).
- Arms: **on** = `OLLAMA_DEFAULT_OPTIONS` (repeat_penalty 1.1, repeat_last_n 64, top_k 40,
  top_p 0.9); **off** = the same with `repeat_penalty 1.0`. They differ in the penalty only.
  On/off interleaved per task. 500 calls.
- Gold regenerated from seed. Per draw, **position** of the answer on the true chain:
  early (below gold), exact, over (above gold), off-chain.
- Unit: task, paired on/off. 95% CI from 10,000 task-level bootstrap resamples (seed 14).

## Pre-registration

- **H1:** at depth 4 the penalty helps: on − off CI lower bound **> 0**. (013's temperature-0
  replay gave +0.10 with a CI spanning zero at n=50, so H1 can fail on power alone.)
- **H2 (the result that would matter):** at depth 12 **or** 16, the penalty hurts: on − off
  CI upper bound **< 0**, **and** more early stops with the penalty on than off.
- **H3:** the penalty reduces overshoots at every depth (count, no test).

**Stated prior, so the result can be scored for surprise:** H1 ~60% (power-limited). **H2
~25%**: the 64-token window covers only ~5 fact-lines, and the shallow results give no sign of
early stopping, so the boring outcome — the penalty helps or does nothing at every depth — is
the most likely one. If H2 fails, write it up as a null and close the line.

## Caveats stated in advance

- One model, one task family, temperature 0. At temperature 0.7, where 001–013 ran, the
  effect could differ.
- Long chains also make the prompt longer and the task harder; that is common to both arms,
  so it shifts the level, not the on − off difference.
- n=50 per depth: a 0.10 effect will not separate from zero reliably.

## Run

```
uv run python experiments/014-penalty-depth/run.py run      # 500 qwen calls
uv run python experiments/014-penalty-depth/run.py report
```

## Result (2026-12-05)

`run.py report`, 500 calls, 0 errors, 2 cap-bound (both arms included):

| depth | off | on | on − off | 95% CI | early off/on | over off/on | mean tokens off/on |
|---|---|---|---|---|---|---|---|
| 2 | 0.56 | 0.58 | +0.02 | [−0.14, +0.18] | 1/4 | 19/16 | 87/97 |
| 4 | 0.40 | 0.52 | +0.12 | [−0.06, +0.28] | 1/4 | 27/18 | 91/141 |
| 8 | 0.50 | 0.36 | −0.14 | [−0.28, +0.00] | 6/8 | 19/23 | 147/174 |
| 12 | 0.46 | 0.56 | +0.10 | [−0.06, +0.26] | 16/12 | 10/8 | 178/223 |
| 16 | 0.68 | 0.52 | **−0.16** | **[−0.28, −0.06]** | **6/16** | 8/8 | 231/288 |

- **H1 not confirmed.** Depth 4: +0.12, CI spans zero. Same direction and size as 013's
  temperature-0 replay (+0.10); n=50 cannot separate it from zero, as pre-stated.
- **H2 confirmed at depth 16 by the pre-registered rule** (−0.16, CI below zero, early stops
  6 → 16) **and not at depth 12**, where the sign is the opposite (+0.10).
- **H3 not confirmed.** Overshoots fall at depths 2, 4, 12 and rise at 8; tied at 16.

### Verdict: weak evidence, not a finding yet

Read across depths the on − off effect alternates sign: +0.02, +0.12, −0.14, +0.10, −0.16. That
is what noise around a small effect looks like at n=50, and H2 had two chances (12 or 16), so
the chance of one cell clearing under no effect is ~5% rather than 2.5%. **The pre-registered
test passed, but one cell out of five, flanked by a cell of the opposite sign, does not
establish "the penalty flips sign with depth".** It needs a single pre-registered test at depth
16 on fresh seeds before it is cited.

### Post-hoc (not pre-registered): the proposed mechanism is half right at best

The mechanism was "the penalty makes another `X reports to Y` line less likely, so it cuts the
listing short". From the traces, zero calls:

- **Outputs are longer with the penalty on at every depth** (87→97 … 231→288 tokens), and
  cite `reports to` only slightly less (depth 16: 18.2 → 16.3 per draw). The penalty does
  not generally shorten enumeration; plausibly it pushes the model to paraphrase and add
  markup instead (unverified).
- Of the **16** penalty-on early stops at depth 16, **7 list fewer than 16 edges** (truncated
  listing, as predicted); **9 list 16 or more and still answer too early** (a misread, not a
  truncation). Of the 6 penalty-off early stops, 0 are truncated.
- Example (penalty on, depth 16): lists 15 true edges, invents "Kepler reports to Nyx (but we
  already counted this…)", then answers the name 4 rungs up. That is the penalty plausibly forcing
  a deviation from a repeated pattern, but the error is a breakdown, not a clean stop.

### Unexplained

Penalty-off accuracy is not monotone in depth (0.56, 0.40, 0.50, 0.46, **0.68**), and
depth 16 beats depth 2. `results/probe_depth_curve.jsonl` (temperature 0, ollama 0.30.10,
penalty on by default then) fell from 0.82 at depth 1 to 0.52 at depth 6. Different seeds, n=50,
and a different server; not investigated. It does mean "depth" in `multi_hop` is not a clean
difficulty axis for qwen at temperature 0.

### Next

**Done in 015 (2026-12-06): did not replicate.** Depth 16, n=150, seeds 9150–9299: on − off
**+0.087** [−0.007, +0.180]; early stops 42 → 31. Line closed. See
`experiments/015-penalty-depth16/README.md`.


- **Replicate depth 16 alone**: penalty on vs off, n=150 fresh seeds (9150–9299), 300 calls,
  ~45 min, one pre-registered test (CI upper bound < 0). This decides whether H2 is real.
  Prior after this run: ~40%.
- If it replicates: the long-chain mechanism is worth a depth-16 error taxonomy (truncation vs
  misread) at temperature 0.7, where 001–013 ran.
- If it does not: close the line. The penalty is then a fix for overshoots at shallow depth on
  this task, and nothing more.
