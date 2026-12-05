# 015 — Does the repeat penalty hurt qwen2.5 at depth 16? (replication of 014's H2)

Started 2026-12-05. Pre-registered before any call; result appended below.

## Question

014 found that ollama's `repeat_penalty 1.1` cost qwen2.5 **−0.16** on `multi_hop` depth 16 at
temperature 0 (95% CI [−0.28, −0.06], n=50, seeds 9100–9149), with early stops going from 6 to 16.
The cell next to it, depth 12, went the other way (+0.10), and across five depths the effect
changed sign four times. 014's verdict: "weak evidence, not a finding yet". This run is
the single pre-registered test that decides whether it is cited.

This is a **replication**, justified because the 014 result came from one cell chosen out of
two chances (depth 12 or 16), with an effective false-positive rate of ~5%.

## Prior work

- See 014: the penalty is Keskar et al. 2019 (CTRL, arXiv:1909.05858). A 2026-12-04 search
  found nothing on decode-time repetition penalty versus multi-step accuracy. arXiv:2504.20131 and
  arXiv:2309.03883 were **not read**, so novelty is still **unverified**. No new search for 015:
  it replicates our own cell.

## Method

Identical to 014 except for depths, n and seeds:

- qwen2.5 7B, ollama 0.40.19, **temperature 0**, bare prompt, `max_tokens 800`, default
  `num_ctx` 4096 (largest 014 prompt: 266 tokens in).
- **Depth 16** (primary) and **depth 20** (secondary); `distractors 6`, `above 2`. Depth 20 is
  the deepest that the generator's 30-name pool allows with these defaults (it needs depth + 9 names).
- **n=150 tasks per depth, seeds 9150–9299** (held-out block, unused; 013 used 9000–9079,
  014 used 9100–9149). This leaves 9300–9399 unused.
- Arms: **on** = `OLLAMA_DEFAULT_OPTIONS` (repeat_penalty 1.1, repeat_last_n 64, top_k 40,
  top_p 0.9); **off** = the same with `repeat_penalty 1.0`. On/off interleaved per task.
  600 calls, ~1h45m at 014's ~10 s/call.
- Gold regenerated from seed. The answer's position on the true chain (early / exact / over /
  off-chain) is recorded as in 014.
- Unit: task, paired on/off. 95% CI from 10,000 task-level bootstrap resamples (seed 15).

## Pre-registration

- **H1 (primary, decides the line):** at depth 16 the penalty hurts: on − off CI upper bound
  **< 0**.
- **H2 (secondary, dose-response):** at depth 20, on − off CI upper bound **< 0**. Read only
  together with H1; it cannot rescue a failed H1.
- **H3 (mechanism, count, no test):** at depth 16, more early stops with the penalty on than off.

Power: 014's depth 16 had 10 discordant tasks out of 50 (20%). At that rate and n=150, the SE
of the paired gap is ~0.036, so **80% power for a true effect of about −0.10**. If 014's −0.16
was inflated by selection and the true effect is −0.05, H1 will likely fail. That outcome is
read as "no effect large enough to matter", not "no effect".

**Decision rule, stated now:**
- H1 passes → the penalty hurts long chains. Next: an error taxonomy at temperature 0.7.
- H1 fails → close the line. The penalty fixes shallow overshoots on this task and nothing more.

**Stated prior:** H1 ~40% (as given in 014's "Next"). H2 given H1 ~70%.

## Caveats stated in advance

- One model, one task family, temperature 0. 001–013 ran at 0.7.
- Same seeds at depths 16 and 20 yield different tasks, but not independent ones (same name
  draws), so H1 and H2 are correlated.
- 014 found penalty-off accuracy not monotone in depth (depth 16 at 0.68 beat depth 2 at 0.56).
  Depth is not a clean difficulty axis here; the on − off difference is what is tested.

## Run

```
uv run python experiments/015-penalty-depth16/run.py run      # 600 qwen calls
uv run python experiments/015-penalty-depth16/run.py report
```

## Result (2026-12-06)

`run.py report`, ollama 0.40.19, 0 call errors, 0 cap-bound. **Stopped at 310 of 600 calls** at
the user's request once depth 16 (the deciding cell) was complete: depth 16 has all 150 tasks,
depth 20 only 5 paired tasks.

| depth | n | off | on | on − off | 95% CI | early off/on | over off/on | off-chain off/on | tokens off/on |
|---|---|---|---|---|---|---|---|---|---|
| 16 | 150 | 0.51 | 0.59 | **+0.087** | **[−0.007, +0.180]** | 42/31 | 25/22 | 7/8 | 218/288 |
| 20 | 5 | 0.60 | 0.60 | +0.000 | [−0.60, +0.60] | 1/2 | 1/0 | 0/0 | 249/298 |

- **H1 not confirmed, and the point estimate has the opposite sign.** The penalty *helps* at
  depth 16 by +0.087 (34 tasks right only with it on, 21 only with it off); the CI just
  includes zero. 015's CI and 014's ([−0.28, −0.06]) do not overlap.
- **H2 not tested.** n=5; the cell is reported only for completeness.
- **H3 not confirmed, reversed.** Early stops fall with the penalty on (42 → 31), where 014
  saw them rise (6 → 16). Outputs are again longer with it on (218 → 288 tokens).

### Verdict

**014's depth-16 effect did not replicate. By the pre-registered rule the line is closed:** the
repeat penalty fixes shallow overshoots on `multi_hop` and has no measured cost at long chains
on qwen2.5 at temperature 0. 014's −0.16 is best read as the false positive its README warned
about: one cell of five that alternated in sign, picked from two chances. Keeping
`OLLAMA_DEFAULT_OPTIONS` on by default needs no change.

### Post-hoc (not pre-registered)

- **Power was overestimated.** 55 of 150 tasks were discordant (37%), against the 20% in 014
  used for the power calculation. The SE of the gap was ~0.049, not ~0.036, so 80% power held
  only for effects of about ±0.14. That limits the conclusion: an effect of −0.10 at depth 16
  would probably have been missed, but the observed sign is positive, so a hidden harm of that
  size is unlikely.
- **Pooling 014 and 015 at depth 16** (n=200, different seeds): on − off = (−8 + 13)/200 =
  **+0.025**. Consistent with no effect at this depth.
- **Penalty-off accuracy at depth 16 fell from 0.68 (014) to 0.51 (015)** on fresh seeds:
  014's anomalously high depth-16 cell was partly seed luck, which bears on 014's "depth is
  not a clean difficulty axis" note.
- At 37% discordance, temperature 0 does not make arms on the same task agree: the
  penalty changes the greedy path on more than a third of long-chain tasks, in both
  directions, roughly cancelling.

Seeds 9150–9299 are now used at depth 16 (and 9150–9154 at depth 20). 9300–9399 remain unused.
