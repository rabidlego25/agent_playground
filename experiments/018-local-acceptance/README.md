# 018 — When can a local answer be accepted without asking Claude?

**Status:** complete, 2026-12-28. Replay only: zero model calls. The predictions below were written
before computing but not committed first, so their order rests on this note alone. Treat the results
on seeds 5000–5194 as exploratory.

## Question

A local model saves frontier tokens only if something cheaper than the frontier model can tell
which of its answers to accept. Three kinds of check are available on stored traces:

- **Agreement with itself:** several qwen2.5 samples give the same answer.
- **Agreement with a different, weaker model:** mistral:7b or llama3.1 gives the same answer.
- **Code:** a script inspects the reasoning, without knowing the answer.
  - `walk` (013's filter): the steps the sample cites do lead to its answer.
  - `cite`: every "X reports to Y" the sample cites is in the question's fact list.

Two numbers matter for each: **precision** (accepted answers that are right) and **coverage** (share
of questions accepted, i.e. frontier calls avoided).

## Prior work

`reports/Token efficient local and frontier LLMs.md` and its notes; plus a search on 2026-12-28:
arXiv:2607.08065 (agreement as a confidence signal), 2607.10139 (cross-model juries), 2607.13918 and
2609.01345 (verifier blind spots), 2611.38055 (escalate when tests fail), 2605.06350 (cascade depth).
These were known from search summaries when the predictions below were written.

## Method

- `multi_hop` depth 4, B1n prompt, temperature 0.7, 800-token cap.
- **Exploration:** seeds 5000–5194, 195 tasks: 15 qwen2.5 samples (004, 006), one each from
  mistral:7b and llama3.1 (005).
- **Second set:** seeds 9000–9079, 80 tasks, 3 qwen2.5 samples (013, repeat penalty restored). It
  has been used to confirm `walk`, but never for agreement, `cite` or any combination.
- Gold regenerated from seeds. Every rule is averaged over all choices of samples, so no result
  depends on which sample came first. 95% intervals from 10,000 task-level bootstrap resamples.
- Target, from the report: **precision ≥ 0.95 with coverage ≥ 0.40.**

## Predictions

Already implied by 013's published reject rates, so not predictions: `walk` alone has precision near
0.95 on the first set and 0.87 on the second.

- **H1.** No agreement rule using up to three calls, same model or mixed, meets the target. (80%)
- **H2.** One mistral:7b answer is a better check on a qwen2.5 answer than a second qwen2.5 answer:
  higher precision, interval above zero, although mistral is right only 0.29 of the time. (65%)
- **H3.** `walk` on a single sample beats three-way agreement on both precision and coverage. (85%)
- **H4 (blind spot).** Unanimity stops helping: even five identical qwen2.5 answers are right less
  than 95% of the time. (50%)
- **H5.** Stopping a five-sample vote once the leader cannot be caught needs 4.0 samples or fewer on
  average. (90%)
- By construction, not a prediction: `walk` and `cite` together accept only right answers, because a
  chain of real facts of the right length can end in one place. Only its coverage is unknown.

## Caveat stated in advance

A ten-line script solves `multi_hop` outright, so nobody should use a language model for it. The task
is a test bench for checks because the truth is known, not an example of useful delegation.

## Result (2026-12-28)

`run.py` → `results-2026-12-28.txt`. 2,925 + 240 stored qwen2.5 samples, 390 from the other models.

**Seeds 5000–5194** (195 tasks; one qwen2.5 sample is right 0.692 of the time)

| Accept when | Calls | Precision [95% CI] | Coverage |
|---|---|---|---|
| always | 1 | 0.692 [0.658, 0.726] | 1.000 |
| 2 qwen2.5 samples agree | 2 | 0.872 [0.835, 0.907] | 0.604 |
| 3 qwen2.5 samples agree | 3 | 0.923 [0.884, 0.957] | 0.453 |
| qwen2.5 and mistral agree | 2 | 0.786 [0.708, 0.853] | 0.281 |
| qwen2.5 and llama3.1 agree | 2 | 0.709 [0.609, 0.791] | 0.209 |
| all three models agree | 3 | 0.699 [0.494, 0.841] | 0.074 |
| `cite` | 1 | 0.755 [0.726, 0.784] | 0.893 |
| `walk` | 1 | 0.950 [0.921, 0.973] | 0.716 |
| **`walk` and `cite`** | **1** | **1.000 (by construction)** | **0.673** |
| 2 agree, both pass `walk` | 2 | 0.972 [0.945, 0.992] | 0.528 |

**Seeds 9000–9079** (80 tasks; one sample right 0.621)

| Accept when | Calls | Precision [95% CI] | Coverage |
|---|---|---|---|
| 3 qwen2.5 samples agree | 3 | 0.912 [0.806, 1.000] | 0.425 |
| `walk` | 1 | 0.870 [0.790, 0.937] | 0.704 |
| **`walk` and `cite`** | **1** | **1.000 (by construction)** | **0.596** |
| 2 agree, both pass `walk` | 2 | 0.949 [0.883, 0.992] | 0.492 |

- **H1 confirmed.** No agreement rule reached the target. The best, three qwen2.5 samples, got 0.923.
- **H2 refuted, with the opposite sign.** A mistral answer is a **worse** check than a second qwen2.5
  sample: precision −0.086 [−0.155, −0.025]. llama3.1 is worse still, −0.163 [−0.258, −0.084].
  Agreement multiplies the odds of being right by 3.04 for a second qwen2.5 sample, 1.63 for mistral
  and 1.09 for llama3.1, which is almost no information.
- **H3 not confirmed.** `walk` accepts far more (0.716 against 0.453) for a third of the calls, but its
  precision advantage is unclear: +0.027 [−0.001, +0.058] on the first set and −0.042
  [−0.138, +0.059] on the second.
- **H4 confirmed on the point estimate only.** Five identical answers are right 0.948 of the time
  [0.905, 0.982]. If errors were independent, the gain from the second sample implies 0.995. On 23 of
  195 tasks the most common of 15 answers is wrong, and sampling more cannot fix those.
- **H5 confirmed.** Early stopping used 3.83 of 5 samples, 23.5% fewer, with the same winner in
  585 of 585 votes.

### What it says

**Checks fail in different places, and that matters more than how good each one is.** `cite` alone is
poor (0.755). `walk` alone looks good but drops from 0.950 to 0.870 on the second set, because samples
that build a consistent chain from an invented fact rise from 0.117 to 0.242 of the errors. Those are
exactly the errors `cite` catches. Together nothing gets through on either set.

**Agreement and code share some blind spots.** On the 23 tasks where the majority is wrong, `walk`
rejects 0.746 of wrong samples, against 0.944 elsewhere. Hard tasks fool both.

### Post hoc: retry until the check passes

Not predicted in advance. Draw a sample, check it, and draw again if it fails, up to a limit.

| Check | Up to | Mean samples | Answered | Precision | Right overall |
|---|---|---|---|---|---|
| `walk` and `cite`, 5000s | 3 | 1.49 | 0.895 | 1.000 | **0.895** |
| `walk` and `cite`, 5000s | 5 | 1.67 | 0.935 | 1.000 | **0.935** |
| `walk` and `cite`, 9000s | 3 | 1.65 | 0.787 | 1.000 | 0.787 |
| `walk` only, 9000s | 3 | 1.44 | 0.900 | 0.863 | 0.777 |

For comparison, 006's plain vote of 15 scored 0.877 for about 4,250 tokens per question. Retrying up
to 3 times scored 0.895 for about 420, and it knows which 0.105 it could not answer. With an
incomplete check, retrying does not lower the error rate among accepted answers; it only accepts more.

### Prior work, read after the run

Read by a web-fetch agent, not in full by the author of this note. arXiv:2607.13918 gives the theory: repeated
checks hit a ceiling set by the share of errors no check can see. arXiv:2609.01345 finds that share
growing from 0.12 to 0.55 as the answering model gets stronger under a fixed checker. arXiv:2607.10139
finds panels of different models beat one model's samples. That does not contradict H2: its members
were all strong, and here the second model was far weaker. None of the five papers compared a code
check with agreement on precision and coverage together.

### Limits

- `walk` and `cite` together nearly amount to solving the task. This shows what a complete check is
  worth, not that one is available for real work.
- One task family and depth. mistral and llama3.1 have one sample each per task, and they are weaker
  than qwen2.5, so H2 says nothing about a different model of **equal** strength.
- `walk` was designed on seeds 5000–5194.

### Next

Test retry-until-checked on a real mundane task where the check is not a solver, such as extracting
fields from files with a source-text check and a count check.
