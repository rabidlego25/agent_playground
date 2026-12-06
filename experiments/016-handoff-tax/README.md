# 016 — The handoff tax: what does splitting one chain across agents cost?

Started 2026-12-06. Pre-registered before any call on the analysis seeds. A 2-seed plumbing
smoke test (seeds 4000–4001, outside the sample, `runs/016_handoff_tax_smoke.jsonl`) ran
first; what it showed is stated below, not hidden.

## Question

From `notes/open-questions.md` ("Configuration"): is there a measurable **handoff tax** per
agent boundary, the information lost when one agent summarizes for another? `multi_hop`
gives a known answer chain, so it can be measured as accuracy against the number of
handoffs.

Two things change at once when a chain is split across k agents. Each agent solves a
**shorter sub-chain**, and k−1 **handoffs** are added. 016 separates them with two relay
arms: one where the harness passes state losslessly, and one where the agents pass free-text
notes.

## Prior work

A search on 2026-12-06 found the following. All of it was read from search summaries, **not
in full**, and is marked unverified.

- arXiv:2611.18642, "Agents Cannot Hand Over What They Have Not Yet Understood". A chain of
  agents passing 300-character notes learned less than one agent with full history, on all six
  models tested. The loss is attributed to repeated compression; a control where the writer
  saw the full record recovered about 70–82% of it. This is the closest result. The task is
  open-ended learning, not a chain with an exact answer, and it does not separate shorter
  subproblems from note loss.
- arXiv:2610.06069, "Attention Tax, Handoff Tax". A stylised model in which each handoff
  costs a fixed tax that must shrink as ~1/L for a chain of length L to keep a success
  target. Theory, not measurement.
- arXiv:2608.24358, "The Handoff Tax: Continuing Non-Native Trajectories in LLM Agents".
  Seen by title only.
- arXiv:2509.21199 (InfoQA, ICLR 2026). Argues that single-pass multi-hop reasoning hits a
  capacity bound and that decomposing into dependent calls helps. This predicts the
  **opposite** sign to H1 below.
- arXiv:2603.16654 (Omanic). Later hops have higher error rates: errors amplify along a
  chain.

What 016 adds, if the unverified summaries are right: an exact-answer task where the
decomposition effect (solo vs lossless relay) and the note effect (lossless relay vs
free-text relay) are measured separately and paired on the same tasks.

## Method

- qwen2.5 7B, ollama 0.40.19, **temperature 0**, `OLLAMA_DEFAULT_OPTIONS` (repeat_penalty 1.1,
  the project default since 013), bare prompt, `max_tokens 800`, `num_ctx` 4096.
- `multi_hop` **depth 12**, `distractors 6`, `above 2`.
- **n=100 tasks, seeds 5000–5099.** This is the development block, not the held-out one.
  016 asks a new question, and no handoff rule was found on these seeds. That leaves
  9080–9099 and 9300–9399 held out for confirming whatever 016 finds.
- Every task runs in five cells, with all cells of a task run together:
  - **solo**: one call, the generator's own prompt.
  - **state, k=2 and k=4**: agent i gets the generator's question form ("Following the
    reporting chain upward from X, who is 12/k levels above X?"), with X set to the previous
    agent's parsed `ANSWER`. The handoff is a single name, passed by code. If an answer is
    unparseable or has no manager, the relay stops and the task counts as wrong.
  - **note, k=2 and k=4**: every agent sees the facts and its role ("agent i of k, each walks
    12/k levels"). Agent 1 also sees the overall task. Agents 2…k see **only** the previous
    agent's note: the text after its last `NOTE:` line, or the whole reply if it wrote none,
    which counts as a format miss. The last agent ends with `ANSWER:`.
- Each relay call uses Ollama seed `task_seed × 10 + agent`, which has no effect at T=0.
- Up to 1,300 calls. The smoke test ran at 7.1 s per call, so the run should take about
  **2 h 35 min**.
- Gold is regenerated from the seed. Each state relay's first-segment answer is scored
  against that segment's own gold.
- Unit: task, paired across cells. 95% CIs come from 10,000 task-level bootstrap resamples
  (seed 16).

## Pre-registration

- **H1 (decomposition, primary):** a lossless relay loses to one agent. state k=4 − solo:
  CI upper bound **< 0**.
- **H2 (the tax proper, primary):** free-text notes cost more than lossless state passing.
  note k=4 − state k=4: CI upper bound **< 0**.
- **H3 (independence, descriptive):** state-relay accuracy ≈ (first-segment accuracy)^k,
  within 0.10. That would mean segment errors compound like independent coin flips. A
  relay well above the product means errors cancel or cluster.
- k=2 cells and the note − solo contrast are reported but not tested.

**Stated priors:**
- H1 ~85%. 014 measured penalty-on accuracy of 0.52 at depth 4 and 0.56 at depth 12, so
  segment accuracy does not rise much as chains get shorter, and four segments should
  compound to about 0.1.
- H2 ~35%. In the smoke test the note arm short-circuited: agent 1, which sees the overall
  task, sometimes walked all 12 levels and wrote the answer into its note. That makes a note
  relay closer to solo than to a state relay, which pushes note − state **up**.

**Power:**
- For H1 the expected gap is about −0.4, and at ~50% discordance the SE is about 0.07.
  Power is ample.
- For H2 the discordance is unknown. At 35% (015's figure) the SE is about 0.06, which gives
  80% power for an effect of about ±0.17. A failed H2 at n=100 means "no tax that large",
  not "no tax".

**Decision rule, stated now:**
- H1 passes → on this model and task, splitting a chain costs through compounding segment
  error before any note is written. The next step tests whether a relay that hands over the
  walked path, so the next agent can verify it, recovers the loss.
- H2 passes → free text costs on top of state. The next step is the note-format sweep from
  `open-questions.md`, including whether rejected alternatives are the valuable part.
- H2 fails with note > state → notes help, probably through short-circuiting. The next step
  hand-codes the notes (does agent 1 solve the whole chain? does the note carry the path?)
  before any further run.
- H1 fails → decomposition does not cost on this task, against the prior. Re-check the
  segment prompts before believing it.

## Smoke test (2 seeds, not analysed)

This was a plumbing check only. Seeds 4000–4001, 25 calls, 0 errors:

| cell | solo | state k=2 | state k=4 | note k=2 | note k=4 |
|---|---|---|---|---|---|
| correct | 2/2 | 0/2 | 0/2 | 1/2 | 0/2 |

- First-segment answers in the state relays were 0/4 correct. The typical miss counted
  steps correctly in the trace and then named the wrong line ("6th step … which is Draco",
  where Draco is the 4th).
- Note relays wrote a `NOTE:` in 8 of 10 handoffs. Two notes were empty (`NOTE:` as the
  last line). One agent 1 wrote "The agent 12 levels above Talos is Solen", which solved the
  whole chain itself.

## Caveats stated in advance

- One model, one task family, temperature 0.
- In the note arm, agent 1 sees the full goal and the state-arm agents do not. This is part
  of what a free-text relay is, not a leak, but it means note − state mixes "notes lose
  information" with "the first agent may do everything".
- `multi_hop` accuracy is not monotone in depth (014), so "shorter is easier" is not
  assumed. That is why H3 is checked against the measured first-segment accuracy, not
  014's numbers.
- Seeds 5000–5099 have been used at depth 4 since 001. At depth 12 they generate different
  tasks.

## Run

```
uv run python experiments/016-handoff-tax/run.py run      # up to 1,300 qwen calls, ~2h35m
uv run python experiments/016-handoff-tax/run.py report
```

## Result (2026-12-06)

`run.py report`, ollama 0.40.19, all 500 episodes, 1,288 calls, 0 call errors. Run 16:00–18:45.

| cell | acc | output tok/task | input tok/task | output tok per correct | format misses |
|---|---|---|---|---|---|
| solo | **0.55** | 227 | 228 | **413** | 1 |
| state k=2 | 0.44 | 280 | 454 | 636 | 1 |
| note k=2 | 0.19 | 349 | 600 | 1,838 | 6 |
| state k=4 | 0.06 | 436 | 880 | 7,264 | 0 |
| note k=4 | 0.21 | 905 | 1,329 | 4,308 | 39 |

Paired contrasts (95% task bootstrap CI, n=100):

| contrast | Δ | 95% CI | discordant |
|---|---|---|---|
| **H1** state k=4 − solo | **−0.49** | [−0.60, −0.38] | 55 |
| **H2** note k=4 − state k=4 | **+0.15** | [+0.05, +0.24] | 25 |
| state k=2 − solo | −0.11 | [−0.23, +0.02] | 41 |
| note k=2 − state k=2 | −0.25 | [−0.37, −0.13] | 45 |
| note k=4 − solo | −0.34 | [−0.46, −0.21] | 54 |

- **H1 confirmed.** Splitting the chain four ways with lossless state passing costs 0.49.
  At k=2 the cost is −0.11, and the CI includes 0.
- **H2 not confirmed, reversed at k=4.** Free-text notes beat lossless state by +0.15 at k=4.
  At k=2 they cost −0.25 (not pre-registered as a test). The note effect changes sign
  between k=2 and k=4, so "the handoff tax" is not one number on this task.
- **H3, independence, holds within the 0.10 tolerance but is uninformative at k=4.**
  First-segment accuracy was 0.67 for 6-level segments and 0.25 for 3-level segments.
  The predicted relay accuracy is 0.67² = 0.45 against 0.44 observed at k=2, and
  0.25⁴ = 0.004 against 0.06 observed at k=4. At k=4 the absolute gap is within 0.10, but the
  observed rate is 15× the prediction, so some errors cancel.

### What drives H1 (post hoc, not pre-registered)

**Short segments overshoot.** Asked "who is 3 levels above X", qwen answered one or more
levels too high in **70 of 100** first segments and was exact in 25. For 6-level segments it
overshot in 29 and was exact in 67. Every segment after the first ran at about the same
rate: 25/100, 25/98 and 23/90 at k=4. So the k=4 relay mostly fails because qwen miscounts
*short* chains, not because anything is lost at the boundary. Why a 3-level question from
mid-chain is so much harder than the 12-level original (0.55) is **unexplained**. It
matches 014's finding that `multi_hop` accuracy is not monotone in depth.

### What drives H2's reversal: hand-coded notes (post hoc, 2026-12-06)

This hand-coding is the step the pre-registered decision rule requires. It was done by my
minion, read-only with no calls. The coding table, with mechanisms read for 51 of 100 tasks
and automatic tags for all 100, is in `note_coding.csv`. The coding scheme was fixed before
reading.

**No note-k=4 task was solved by a real relay.** The 21 correct tasks were all read in full:

| mechanism (correct, n=21) | count |
|---|---|
| agent 1 walked all 12 levels itself and the answer survived | 8 |
| a later agent restarted from the original start and walked all 12 | 5 |
| empty or garbled last note, agent 4 guessed a start and landed on gold | 5 |
| compensating errors | 3 |
| a true relay, each segment correct | **0** |

Failures were read for a random sample of 30 of 79 (`random.seed(16)`), with replies cut
to their start and end:

| mechanism (failed, n=30 sampled) | count |
|---|---|
| miscount: agent 1's 12-level answer wrong (17), or a later restart miscounted over a right one (5) | 22 |
| overwalk: right answer reframed as a starting point and walked past | 5 |
| lost in a note (one was the only clean relay in the sample, whose last note was empty) | 2 |
| a later agent walked only its 3-level share from the start | 1 |

Programmatic counts, spot-checked:
- Agent 1 states a 12-level answer in 86 of 100 k=4 tasks, and 53 of those are right,
  close to solo's 0.55.
- The relay keeps 14 of those 53. It gets 7 more from the 33 tasks where agent 1 was wrong,
  and none from the 14 where it gave no answer.
- At k=2 the "walk 6 levels" framing makes agent 1's note hand over a midpoint: it carries a
  right 12-level answer in only 16 tasks, against 44 at k=4. 16 last agents walked only their
  6-level share from the start.

**Reading.** Note k=4 does not behave as a relay. It is roughly "solo, then three chances to
corrupt the answer", and that beats state k=4's four 3-level segments at 0.25 each.
At k=2 the shortcut works less often, and state k=2's 6-level segments are strong (0.67). The
H2 sign flip is a property of this harness, not a general handoff tax. The k=2 midpoint
mechanism is **inferred, not tested**. The 5 empty-note successes come from n=10 and are
unexplained, so treat them as luck until checked.

### The short-chain overshoot (post hoc, 2026-12-06, 0 calls)

Positions of answers from 014 (penalty on, the generator's own prompt) and 016's state
segments:

| source | levels asked | levels above the answer | exact | over | over by exactly +1 |
|---|---|---|---|---|---|
| 014 solo | 2 | 2 | 0.58 | 0.32 | 16/16 |
| 014 solo | 4 | 2 | 0.52 | 0.36 | 15/18 |
| 016 state agent 1, k=4 | 3 | 11 | **0.25** | **0.70** | 51/70 |
| 016 state agent 1, k=2 | 6 | 8 | 0.67 | 0.29 | 18/29 |
| 014 solo | 8 | 2 | 0.36 | 0.46 | 17/23 |
| 016 solo | 12 | 2 | 0.55 | 0.27 | 21/27 |
| 014 solo | 16 | 2 | 0.52 | 0.16 | 6/8 |

- **Not caused by starting mid-chain.** Agent 1 starts at the original start and still
  overshoots 70% of the time.
- **Mostly one level too high**, not "walk to the top": at most 6% of these answers are the
  root.
- **Short questions overshoot.** At 2–8 levels the overshoot rate is 32–46%. At 12–16 levels
  it falls to 16–27%, and stopping early becomes the main error.
- 016's 70% at 3 levels differs from 014's short tasks in two ways at once: 11 levels above
  the answer instead of 2, and about 20 facts instead of about 11. These data cannot separate
  the two. A ~200-call test with depth 3, `above` 2 vs 11, and a third arm padding the fact
  list instead would.

### In the token-efficiency framing (2026-12-06 project direction)

**Solo is both the most accurate cell and the cheapest per correct answer: 413 output tokens,
against 636 for the best relay and 7,264 for the worst.** Every split of this task bought
lower accuracy with more tokens. On a single-thread reasoning chain, decomposing across calls
is a cost and not a lever.

### Verdict

Splitting a 12-level chain across agents costs qwen2.5 a lot, −0.49 at k=4. Most of that
cost comes from qwen being worse at short sub-chains (70% overshoot at 3 levels), not from
information lost at the handoff. Free-text notes do not add a consistent tax on top: −0.25
at k=2, +0.15 at k=4. The hand-coding the decision rule asked for is done (above): no note relay
succeeded as a relay. Under the new project direction, the more useful follow-up is the
short-chain overshoot itself, because it decides how cheap a decomposed solution can be.
