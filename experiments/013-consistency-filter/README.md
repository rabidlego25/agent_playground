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

## Result (2026-12-04)

`run.py report`, 240 calls, 0 errors, 0 cap-bound, ollama 0.40.19:

| seeds 9000–9079, n=80, k=3 | solo | plain vote | filtered vote | oracle (any of 3 right) |
|---|---|---|---|---|
| held-out | 0.487 | 0.483 | **0.756** | 0.775 |

- **H1 confirmed.** Filtered − plain = **+0.273**, 95% paired task bootstrap CI
  **[+0.185, +0.367]**. The filter helps on 26 tasks, hurts on 0, ties on 54. It recovers 0.273
  of the 0.292 gap between vote and oracle.
- **H2 failed, high.** +0.273 is outside the pre-registered [+0.06, +0.18]. Cause below: the
  baseline was far weaker than the stored one, so there was more to recover.
- **H3 confirmed.** Rejects **0.854** of wrong draws and **0.009** of correct ones.

### Post-hoc: the baseline moved because ollama did (not pre-registered)

Held-out solo was 0.487 against 0.692 on the stored 5000-series draws. To separate seeds from
the 2026-11-30 ollama upgrade, `run.py diag` re-drew 30 stored tasks (5000–5029) with 004's
exact sample seeds (`seed*10 + 300 + j`, j=0..2): same task, prompt, temperature, cap and seed;
only ollama differs. 90 calls, added and committed (`6c7f9b9`) before running.

| seeds 5000–5029, n=30, k=3 | solo | plain vote | filtered vote |
|---|---|---|---|
| stored, ollama 0.30.10 | 0.689 | 0.700 | 0.933 |
| re-drawn, ollama 0.40.19 | 0.533 | 0.511 | 0.867 |

Solo change **−0.156**, 95% CI **[−0.278, −0.033]**, paired by task; 0/90 draws textually
identical. Today's 5000-series solo (0.533) is close to the held-out 0.487, so **the upgrade, not
the seeds, explains most of the drop.** This is not "the same draw re-sampled" — the sampler
changed, so seed equality only pairs the tasks.

### What this means

- **The filter holds on fresh seeds and across both ollama versions**: +0.233 stored, +0.356
  re-drawn on 5000–5029, +0.273 held-out. Its gain scales with how often qwen miscounts, which
  is what got worse.
- At k=3 it brings the vote to within 0.019 of the k=3 oracle. **006's selection gap is almost
  entirely derivation/answer mismatch**, catchable without gold on a task where the chain is
  checkable. Method is prior art (Sanyal et al. 2024); this is a replication with a parser in
  place of a learned verifier.
- **Bigger consequence: qwen2.5 under ollama 0.40.19 is ~0.16 less accurate on B1n multi_hop
  than every stored qwen baseline in the repo.** No new qwen result is comparable to a stored
  one without a same-version control. Cause not investigated: candidates are changed default
  sampling options (top_k/top_p/repeat penalty), the chat template, or the model blob. n=30,
  one prompt, one task family.

Caveats: `env.python` recorded 3.10.13 (uv's pick), not the 3.14 the earlier runs used —
irrelevant to model calls, noted for provenance. The parser is specific to `multi_hop` phrasing.

### Cause: ollama 0.40.19 dropped the default repeat penalty (post-hoc, 2026-12-04)

Summary and implications: [`notes/2026-12-04-ollama-repeat-penalty.md`](../../notes/2026-12-04-ollama-repeat-penalty.md).

Three diagnostics, each committed before it ran:

1. **Not the prompt or the model.** Prompt token counts are identical on all 30 diagnostic
   tasks (old = new), so the template and tokenisation did not change; the model blob predates
   both versions.
2. **Greedy decoding changed too** (`diag_temp0.py run`). Replaying the 50 stored temperature-0
   depth-4 prompts from `results/probe_depth_curve.jsonl`: accuracy 0.600 → 0.500
   (−0.100, CI [−0.260, +0.060]), 1/50 texts identical, mean output 120 → 93 tokens. So not
   top_k/top_p, which cannot change an argmax; but the repeat penalty acts on logits first.
3. **Pinning the penalty restores the old outputs** (`diag_temp0.py variants`, first 10 prompts):

   | options sent | greedy text identical to 0.30.10 |
   |---|---|
   | none (server default) | 0/10 |
   | `repeat_penalty: 1.0` | 0/10 |
   | `repeat_penalty: 1.1, repeat_last_n: 64` | **9/10** |
   | same + `top_k: 40, top_p: 0.9` | 9/10 |

   0.30.10 applied `repeat_penalty 1.1` by default; 0.40.19 behaves as 1.0.
4. **And restores accuracy at temperature 0.7** (`run.py diag_pinned`, the same 30 tasks and
   seeds as above, classic options pinned):

   | seeds 5000–5029, k=3 | solo | plain vote | filtered vote |
   |---|---|---|---|
   | stored, 0.30.10 | 0.689 | 0.700 | 0.933 |
   | 0.40.19, server defaults | 0.533 | 0.511 | 0.867 |
   | 0.40.19, classic pinned | **0.733** | 0.744 | 1.000 |

   Solo change vs stored **+0.044**, CI [−0.056, +0.144]: recovered. 3/90 texts identical —
   the sampler's random stream differs, the distribution does not, as far as n=30 can tell.

So for qwen2.5 on this task a repetition penalty is worth ~0.16–0.20 accuracy, and it was being
applied silently. Plausible mechanism (unverified): penalising repeated tokens discourages
re-listing the chain, and the dominant error is a miscounted hop.

### What changes in 013's result

The held-out run used server defaults, i.e. **no** penalty, which is why its baseline was 0.487
and why H2 missed high. H1 and H3 stand for that configuration. With the penalty pinned, the
5000-series diagnostic shows the filter still adds +0.256 (n=30, exploration seeds). A
held-out re-run with the options pinned would give the gain at the configuration every stored
baseline used; not run.

Within this repo, 013 is the only ollama trace written after the upgrade, so no other result
is affected. `../llm-efficiency` has post-upgrade traces; not checked.

### Re-run with the penalty restored: pre-registration (2026-12-04, before any draw)

Decided 2026-12-04: `lib.models.Ollama` now sends 0.30.10's options by default
(`OLLAMA_DEFAULT_OPTIONS`). `run.py samples_pinned` re-draws the same held-out tasks and sample
seeds (9000–9079, k=3, 240 calls) under them; `013_samples.jsonl` is kept as the
server-defaults run. The filter, tie rule and bootstrap are unchanged.

This gives the original H2 a fair test: its +0.12 prediction came from draws made with the
penalty on.

- **H1′:** filtered beats plain at k=3, 95% paired CI lower bound > 0.
- **H2′:** gain **+0.12**, inside **[+0.06, +0.18]** (the original H2, unchanged).
- **H3′:** rejects ≥ 0.80 of wrong draws and ≤ 0.05 of correct ones.
- **Baseline check:** solo inside **[0.60, 0.78]**, i.e. near the stored 0.692 and the pinned
  diagnostic's 0.733, not near the unpinned 0.487. Outside it means the penalty is not the
  whole story on these seeds.

### Re-run result (2026-12-04)

`run.py report_pinned`, 240 calls, 0 errors, 0 cap-bound, `OLLAMA_DEFAULT_OPTIONS` sent:

| seeds 9000–9079, n=80, k=3 | solo | plain vote | filtered vote | oracle |
|---|---|---|---|---|
| server defaults (no penalty) | 0.487 | 0.483 | 0.756 | 0.775 |
| **penalty restored** | **0.621** | **0.700** | **0.785** | 0.800 |

- **Baseline check passed:** solo 0.621, inside [0.60, 0.78] but at the low end. Restoring the
  penalty is worth **+0.133** [+0.050, +0.217] solo on identical tasks and seeds — the
  ollama finding replicates on held-out seeds. Held-out tasks may simply be harder than
  5000–5029 (0.733); n=30 vs 80 cannot say.
- **H1′ confirmed:** gain **+0.085**, 95% CI **[+0.033, +0.146]**. Helps on 9 tasks, hurts on 0.
- **H2′ confirmed:** +0.085 is inside [+0.06, +0.18], below the +0.12 point prediction.
- **H3′ failed:** rejects **0.758** of wrong draws (pre-registered ≥ 0.80) and 0.013 of correct
  ones (≤ 0.05, passes). With the penalty on, more wrong draws have a self-consistent chain —
  i.e. a larger share of errors are invented or misread edges, which a self-consistency check
  cannot catch by construction.

### Verdict

At the configuration every stored baseline used, the filter is a real but modest gain:
**+0.085 at k=3**, closing 0.085 of the 0.100 vote–oracle gap, never hurting a task. Without the
penalty it looked three times larger (+0.273) because the model made far more of the one error
type it catches. **The effect size of a filter depends on the error mix, and the error mix
depended on a sampler default nobody set.** The method is prior art (arXiv:2402.03686); the
repo-specific result is that decomposition.

### Next

- Does qwen recover the filter's gain by checking itself, with no parser?
- Classify wrong draws (miscounted hop / misread edge / invented edge) with and without the
  penalty, from the four 013 trace files already on disk: zero calls, and it tests the
  mechanism proposed in `notes/2026-12-04-ollama-repeat-penalty.md`.
