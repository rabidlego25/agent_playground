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
