# 013 — Does a parser self-consistency filter close 006's selection gap on fresh seeds?

Started 2026-12-04. Pre-registered before any draw; result appended below.

## Question

006 left a **0.102** gap between its oracle (0.979: at least one of 15 draws is right) and its
k=15 plurality vote (0.877) on `multi_hop` depth 4, qwen2.5, B1n. The gap is a selection
problem: the right answer is in the pool and the vote does not pick it.

On 2026-12-04, inspecting the stored 5000-series draws (004's 7 + 006's 8 per task, all
post-shortcut-fix), a filter that needs no gold answer closed ~70% of it:

> Keep a draw only if walking **its own cited** "X reports to Y" edges from the subject, for the
> number of hops the question states, lands on the draw's answer. Vote over kept draws; if none
> is kept, vote over all.

| stored, 195 tasks | plain vote | filtered vote | oracle |
|---|---|---|---|
| k=15 | 0.876 | **0.949** | 0.979 |
| k=3 (200 subsamples) | 0.773 | **0.895** | — |

It rejects 796/901 wrong draws (0.883) and 36/2024 correct ones (0.018). Only 254 of the 901
wrong draws cite an edge not in the facts, so most errors are a miscounted hop or an answer
read off the wrong rung of a correct chain, not an invented edge.

**That rule was found by inspection on seeds 5000–5194**, which every experiment since 001 has
used. This run is its confirmation on the locked held-out block.

## Prior work

- **Self-consistency** (Wang et al. 2022, arXiv:2203.11171): sample several reasoning paths and
  take the plurality answer. This is 006's vote and this run's baseline.
- **Filtering paths by whether they support the answer** (Sanyal et al. 2024, arXiv:2402.03686):
  a fine-tuned Flan-T5 entailment verifier drops "reasoning paths that don't support the
  model's prediction" before aggregating, "a 6% accuracy improvement on average across three
  MCQ datasets", with larger gains for weaker base models. They filter inconsistent rationales,
  not non-factual ones — the same split as here. (Read from the abstract and figure captions
  only; the body was not read.)

**So the method is not new, and this is a replication** in a different setting. It replaces a
learned verifier with a deterministic parser on a task where entailment is checkable exactly,
and measures it on a 7B local model. What is specific to this repo is the error decomposition
(derivation slips vs. invented edges) and whether the gain survives at small k, where a filter
is cheapest to deploy. Justification for spending the run: 006's gap is the largest open number
in the repo, and this is the first use of the held-out seeds.

## Method

- Seeds **9000–9079** (n=80 tasks), `multi_hop` depth 4. First use of the 9000–9399 block.
- qwen2.5 7B via ollama 0.40.19, B1n prompt (loaded from 001), temperature 0.7, max_tokens 800:
  006's configuration exactly. Sample seed `seed*10 + 300 + j`, j = 0..2.
- **K = 3 draws per task**, 240 calls. k=3 because the stored gain was largest there and it is
  the cheapest deployment.
- Gold regenerated from `seed` + `config.difficulty`, never from stored flags or `outcome`.
- Unit: task. Paired difference (filtered − plain) per task; 95% CI from 10,000 task-level
  bootstrap resamples (seed 13).
- The filter, tie rule (fractional credit over tied answers) and fallback are frozen in
  `run.py` at the commit that adds this README.

## Pre-registration

- **H1 (primary):** filtered k=3 vote beats plain k=3 vote. Confirmed iff the 95% paired
  bootstrap CI lower bound is **> 0**.
- **H2 (magnitude):** the gain is **+0.12**, inside **[+0.06, +0.18]**. The stored k=3 gain is
  +0.122; the band is ±2σ of an unpaired gap (0.063), generous because n=80, not 195.
- **H3 (mechanism):** the filter rejects **≥ 0.80** of wrong draws and **≤ 0.05** of correct ones
  (stored: 0.883, 0.018).

If H1 fails, the 5000-series result was a property of those seeds or of the pre-upgrade ollama,
and the gap is not answer/derivation mismatch in general. If H1 holds and H2 lands low, the
filter works but the inspection overstated it — the expected shape for a post-hoc rule.

## Caveats stated in advance

- ollama was 0.30.10 for the stored draws and is 0.40.19 now; temperature-0.7 outputs are not
  comparable draw-for-draw, only in distribution.
- One model, one task family, one depth. The parser depends on `multi_hop`'s phrasing; it is a
  ceiling on what a checkable-entailment filter can do, not a general method.
- n=80 at k=3: a gain near +0.06 will have a CI that touches zero.

## Run

```
uv run python experiments/013-consistency-filter/run.py stored    # reference, no calls
uv run python experiments/013-consistency-filter/run.py samples   # 240 qwen calls
uv run python experiments/013-consistency-filter/run.py report
```

## Result

Pending.
