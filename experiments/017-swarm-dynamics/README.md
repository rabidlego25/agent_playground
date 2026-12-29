# 017 — Does a swarm forget a bad start, and does showing agents their own answer change that?

**Status:** pre-registered 2026-12-28, before any model call. Complete 2026-12-29
(017a 2026-12-28, 017b 2026-12-29).

## Question

A group of agents reads each other's answers and answers again, round after round. If it starts
out wrong, does it recover or lock in? The answer depends on how strongly one round's answers
determine the next.

Stored data give a first estimate, with a gap in it: no revising agent in 001–009 was shown its
own previous answer (see 010's second correction). 017a measures what showing it does to a
single step. 017b runs real swarms and tests whether the single-step rule predicts them.

## Prior work

Searched 2026-12-28. The first five were read in part (arXiv HTML, main text; appendices mostly
unread), so "not found" below means not found in the parts read. The last two are from search
summaries only.

- **arXiv:2409.02822** (De Marzo et al.). Binary opinions with no right answer, fully connected,
  N=50 to 1000. Adoption fits `tanh(βm)`, with order emerging at β=1. The agent's own opinion is
  explicitly left out of the prompt.
- **arXiv:2608.02827** (Okawa). Biased consensus appears once conformity passes a threshold set by
  initial bias and noise. The synthetic tasks have no right answer.
- **arXiv:2606.02646** (Bertalanič & Fortuna). Tasks with ground truth, Qwen2.5-7B among the
  models, N up to 30. Agents see their previous answer, per an appendix read only in summary.
  Debate and self-correction give similar team accuracy. No contrast of starting states found.
- **arXiv:2609.35813** (Itkin). The closest. Fits a logistic one-step policy with the agent's own
  state as an input, rolls it out, and scores it against held-out trajectories. Better one-step
  prediction did not reliably mean better collective prediction. The target is opinion, not
  correctness, and its new runs start balanced.
- **arXiv:2611.12256** (Baumann & Starnini). Measures mistral:7b's response to m of k peers and
  predicts cascade sizes with mean-field theory. No right answer; queries are stateless.
- **arXiv:2510.07517** (Choi et al.). Defines conformity and obstinacy in debate, reports that
  deferring to peers is more common than self-bias, and removes both by anonymising. **017a's H2
  partly replicates this.**
- **arXiv:2603.04582**. Models judge their own actions more favourably than others'.

**What 017 adds, as far as was read:** exact gold answers; starting state set experimentally to
all-right or all-wrong; the same text shown as "yours" or as a peer's; and a one-step rule frozen
before the swarm it has to predict.

## What stored traces already say (zero calls)

`forecast.py` → `forecast-2026-12-28.txt`. A logistic rule fitted to 008 + 009's 1,112 revisions:
P(correct) as a function of the task's solo accuracy and the fraction *x* of shown peers that are
correct.

- **D**, the one-step difference between "everything shown is right" and "everything shown is
  wrong", is **0.61** on 017a's tasks. If each round passes on a fraction D of the gap, the gap
  dies out for D < 1 and persists as D approaches 1.
- Iterated on 017b's 20 tasks, the accuracy gap between all-right and all-wrong starts is:

| rule | D | round 1 | 2 | 3 | **4** |
|---|---|---|---|---|---|
| fitted, own answer hidden | 0.60 | 0.60 | 0.36 | 0.21 | **0.13** |
| fitted + own answer worth one peer | 0.78 | 0.78 | 0.61 | 0.48 | **0.38** |
| fitted + own answer worth two peers | 0.88 | 0.88 | 0.79 | 0.71 | **0.63** |
| peer coupling doubled | 0.88 | 0.88 | 0.78 | 0.68 | **0.60** |

Only the first row is a forecast (95% range from kernel uncertainty: 0.07 to 0.19). The others are
what-ifs that show the scale.

## Method, common to both parts

- qwen2.5 7B, ollama 0.40.19, `OLLAMA_DEFAULT_OPTIONS`, temperature 0.7, `max_tokens` 800,
  `num_ctx` 4096. `multi_hop` depth 4, distractors 6, above 2.
- Messages are full stored draws from 004 (7 per task) and 006 (8 per task), B1n prompt. They were
  generated on ollama 0.30.10; here they are only text to be read.
- Gold regenerated from the seed, never read from `outcome`.
- Tasks come from the 5000–5194 block, because the stored draws exist only there. 017a and 017b use
  **disjoint** tasks, fixed by `forecast.split()`: 97 with at least 3 distinct right and 3 distinct
  wrong texts, and 20 with at least 4 of each. Both sets exclude tasks qwen nearly always or
  nearly never solves (solo 0.61 and 0.56, against 0.69 overall).
- Confidence intervals: 10,000 task-level bootstrap resamples, paired by task, seed 17.
- Input and output tokens are reported for every cell.

**Prompts.** Hidden: 001's `PEER_TEMPLATE`, loaded rather than copied. The other two end with the
same closing paragraph and differ from each other only in who the first answer belongs to:

```
SELF   {original}

       You and several other assistants were asked the question above independently.
       The full answers follow.

       You said:
       {own}

       Assistant A said: ...      Assistant B said: ...

PEER   {original}

       Several assistants were asked the question above independently.
       The full answers follow.

       Assistant A said:
       {own}

       Assistant B said: ...      Assistant C said: ...
```

No digits appear in the wrapper, because 001 showed a digit there gets read as the hop count.

## 017a — the one-step rule

The peers shown are 0, 1 or 2 right out of 2, in random order. The third answer ("own") is a right
or a wrong draw of the same task. No text repeats within a prompt. Peers and own answer are
**assigned**, so regression to the mean cannot produce an effect.

| arm | cells | calls per task |
|---|---|---|
| hidden | 3 peer mixes | 3 + 4 extra |
| self | 3 peer mixes × own right/wrong | 6 + 4 extra |
| peer | 3 peer mixes × same text right/wrong | 6 |

The extra calls give three per task in the four cells H1 rests on. For each task, the peer mix and
own text are identical across arms. **97 tasks × 23 = 2,231 calls, about 4 h.**

- **D_arm** = accuracy with everything shown right − accuracy with everything shown wrong.
- **W_arm** = accuracy with own right − own wrong, averaged over the three peer mixes.

**Hypotheses.** Two primaries, each tested with a 97.5% CI:

- **H1:** showing an agent its own answer strengthens coupling. **D_self − D_hidden, CI lower
  bound > 0.** Prior 50%. If the own answer is just one more voice, 009 predicts no change: three
  wrong peers did the same damage as two (−0.460 against −0.448).
- **H2:** the label matters. **W_self − W_peer, CI excludes 0**, two-sided. Prior: 35% negative
  (own answer discounted, as 2510.07517 suggests), 20% positive, 45% no detectable difference.

**Power (80%):** H1 detects 0.14, where an own answer worth one peer would give about 0.18. H2
detects 0.15. A null H2 rules out only effects larger than about that. Both figures assume the
effect is the same on every task; if it varies, real power is lower.

**Anchor check:** hidden D should land within 0.15 of 0.61. If it does not, the old rule does not
carry over to the current ollama and the 0.13 forecast is withdrawn. H3's threshold stays.

## Between the parts: freeze the forecast

Refit the rule on 017a only, with own-answer terms for the self arm. Commit the coefficients and
the four-round forecasts for 017b's 20 tasks **before any 017b call**.

## 017b — the swarm

Eight agents. In each round every agent reads two different randomly chosen peers' latest full
answers, and all update together, for four rounds. Two starts (all-right, all-wrong) × two arms
(hidden, self). Starting answers are stored draws, none used by more than two agents.
**20 tasks × 2 × 2 × 32 = 2,560 calls, about 5 h.**

Outcome: **G4**, the round-4 gap in mean agent accuracy between the two starts, 95% CI over tasks.

- **H3 (no lock-in):** with own answers hidden, the CI upper bound on G4 is **< 0.35**. The
  forecast is 0.13; doubled coupling would give 0.60, so the threshold separates them. Prior 80%.
  Power is 0.95 if the fitted rule is right.
- **H4 (the one-step rule predicts the swarm):** in the self arm, the CI of observed − forecast G4
  lies **within ±0.20**. Prior 45%. The CI half-width should be about 0.13, so this passes only if
  the forecast is off by less than about 0.07. The same check is reported for the hidden arm.
  Comparison forecasts: D⁴, and "the self arm behaves like the hidden arm".
- Descriptive: G4 self − G4 hidden, the full trajectories, and the rule's error in round 1 against
  rounds 2–4. If the rule fails only later, revised answers persuade differently from first ones.

## Decision rule, stated now

- **H1 passes:** memory strengthens coupling. The self arm is the one that matters for real agents,
  which normally keep their history, and G4 self shows whether it reaches lock-in.
- **H1 fails:** 001–009's missing own answer probably did not distort their coupling by more than
  about 0.14.
- **H3 fails:** a swarm locks in despite a weak one-step rule. Read the round 2–4 errors before
  proposing any mechanism.
- **H3 and H4 pass:** swarm outcomes on this task can be computed from single calls. Next,
  use the rule to find where lock-in begins (more peers, answers without reasoning) and
  confirm on seeds 9300–9399.
- **H4 fails:** do not extrapolate the rule to other group sizes or round counts.

## Weaknesses, stated in advance

- One model, one task family, one depth.
- All-right and all-wrong starts are extremes. This measures memory of the start, **not** whether a
  swarm beats a vote at equal tokens. 006's 15-sample vote (0.877) remains the bar for usefulness.
- The hidden prompt says "Three assistants" while showing two, as it has since 001. It is kept so
  the anchor check is fair, which means D_self − D_hidden includes a small wording difference. H2
  does not have this problem.
- The old rule was fitted on tasks overlapping 017b's. The rule that H4 tests is not.
- "Right or wrong" discards which wrong answer an agent holds. Two peers sharing a wrong answer
  count the same as two different wrong answers (0.209 against 0.180 correct in stored data, the
  latter n=61).

## Before running

1. Review and commit this file.
2. Write `run.py` with the analysis included. Smoke-test it on two tasks outside both sets and
   commit it before any analysis call. The smoke test also replaces the time estimates, which come
   from September's 6.1 s per two-peer call.
3. Run 017a, commit the frozen forecast, then run 017b.

## Smoke test (2 tasks outside both sets, not analysed)

2026-12-28, seeds 5004 and 5013, 110 calls, 0 errors, 0 format misses, 0 cap-bound, largest prompt
894 tokens. 5.6 s per 017a call and 4.8 s per 017b call, so about 3.5 h each. These tasks have only
two distinct texts per side, so prompts repeat a text here; the analysis tasks do not allow that.
The analysis was also run end to end on a simulated model with known effects and recovered them.

## Result of 017a (2026-12-28)

97 tasks, 2,231 calls, 1 format miss, 0 cap-bound. Full table: `report-a-2026-12-28.txt`.

| Quantity | Estimate | CI |
|---|---|---|
| D hidden | +0.595 | [+0.515, +0.667], 95% |
| D self | +0.636 | [+0.550, +0.718], 95% |
| **H1:** D self − D hidden | +0.041 | [−0.069, +0.151], 97.5% |
| W self | +0.552 | [+0.486, +0.620], 95% |
| W peer | +0.402 | [+0.337, +0.471], 95% |
| **H2:** W self − W peer | +0.150 | [+0.056, +0.243], 97.5% |

- **Anchor passed:** hidden D is 0.595 against 0.606, so the 0.13 forecast stands.
- **H1 not confirmed.** Showing an agent its own answer did not clearly strengthen coupling. An
  increase of up to about 0.15 is not ruled out.
- **H2 confirmed.** The same text counts for more when it is labelled the agent's own.
- **Descriptive:** the label acts mostly on wrong answers. Averaged over peer mixes, accuracy after a
  wrong own answer was 0.302 labelled "yours" and 0.426 labelled as a peer's; after a right one,
  0.855 and 0.828. With two right peers, agents recovered from a wrong answer 0.433 of the time when
  it was theirs and 0.639 when it was a peer's.

**Frozen forecast for 017b** (`forecast-017b.json`, round-4 gap): hidden 0.114, self 0.180.

## Result of 017b (2026-12-29)

20 tasks, 80 swarms, 2,560 calls, 5 format misses. Full table: `report-b-2026-12-29.txt`.

| Round-4 gap between right and wrong starts | Observed [95% CI] | Frozen forecast | Observed − forecast [95% CI] |
|---|---|---|---|
| hidden | 0.331 [0.169, 0.500] | 0.114 | +0.218 [+0.054, +0.385] |
| self | 0.338 [0.150, 0.506] | 0.180 | +0.158 [−0.031, +0.326] |

- **H3 not confirmed.** The upper bound is 0.500, above the 0.35 limit. About a third of the starting
  difference was left after four rounds, and it barely moved between rounds 3 and 4.
- **H4 not confirmed.** The self interval reaches +0.326, outside ±0.20. It also includes zero, so a
  miss is not established in that arm. In the hidden arm the forecast was clearly too low.
- **Showing own answers made no visible difference** to the gap: +0.006 [−0.169, +0.188].
- **Single swarms differ widely.** Of 40 swarms that started all wrong, 8 ended with no right agent and
  5 with all eight right. Of 40 that started all right, 14 ended with all eight right.

By the decision rule: do not extrapolate the one-step rule to other group sizes or round counts.

### Post hoc: where the rule misses

Not pre-registered. `posthoc_b.py` → `posthoc-b-2026-12-29.txt`.

- **Round 1 was forecast well.** The gap was 0.625 and 0.644 against 0.584 and 0.653. The error builds up
  in rounds 2–4.
- **The average one-step error hides it.** It is within 0.041 in rounds 2–4, because the rule is too low
  after right starts and too high after wrong starts. In the hidden arm those differ by +0.107
  [+0.038, +0.176].
- **Peers seem to pull harder in later rounds.** Within a task, two right peers against two wrong ones
  moved accuracy 0.116 [+0.008, +0.219] more than the rule says in the hidden arm, and 0.089
  [−0.013, +0.190] more in the self arm. This is weak evidence.
- **Wrong agents converge.** Among agents still wrong after a wrong start, the share holding the most
  common wrong answer rose from 0.700 to 0.830 over four rounds. The rule ignores which wrong answer a
  peer holds. Fewer swarms are counted in later rounds, and this was not shown to cause the miss.
- **Differences between tasks** could explain part of the self arm's miss (0.277 against 0.172 when each
  task keeps its own gap) but almost none of the hidden arm's (0.162 against 0.153). That estimate is
  rough.

### Notes on the run

The Mac slept during part of the run (lid closed), so it finished at 04:21. No calls were lost.
