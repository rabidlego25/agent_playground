# 019 — Does the decider count heads or evidence?

**Status:** pre-registered 2026-12-29, before any main-run call. Complete, run 2026-12-29; results at the end.

## Question

Group A has eight agents, B has one, and C decides. If A is wrong and B is right, does C follow A because
there are more of them? And if C is told that A's eight reports rest on one person's working, does it treat
them as one report or still as eight?

If nine equal colleagues work separately and eight agree, siding with the eight is sensible. So C being
wrong is not by itself undue influence. The one-source condition is what separates counting heads from
weighing evidence.

## Prior work

Searched 2026-12-29 (three searches). The first two were read in part, much of it as a summary; the rest are
from search results only. The search was not exhaustive.

- **arXiv:2610.06192** ("Copies or Sources?"). Aggregators read sensor logs in which one reading is repeated.
  A copy got 0.06 to 0.42 of the weight of an independent reading; telling the model about shared origin
  cut that to 0.08 or less. Four API models, no small local model, no written arguments.
- **arXiv:2607.05545**. Six open models including Qwen2.5 1.5B, 3B and 7B. Repeating a wrong answer sways
  models about as much with no speaker named (66.5% of right answers flipped) as with named peers. No
  one-group-against-another design. This is why the `headcount` cell exists.
- **arXiv:2501.13381**. Llama3-70B's conformity rate fell from 69.9% to 32.6% when the majority shrank from
  6 to 3.
- **arXiv:2601.05384**. Some models conform more up to 10 peers, others level off near 3.
- **arXiv:2611.09203**. LLM judges accept copied news reports as confirmation.
- **008 and 009 here.** Accuracy follows the fraction of peers that are right, for 2 or 3 peers.

**What 019 adds, as far as was read:** the same written reports shown as eight colleagues, eight colleagues
with one source, or one message; both truth directions on every puzzle; and one family at four sizes.
H1 is close to a replication. H2 is the reason to run it.

## Method

- **Puzzle** (`chain.py`): `multi_hop` retold as an expense request passed along a chain of signatures. "Who is
  the 3rd / 4th / 5th person to sign?" The planted wrong answer is one step too far. 32 puzzles at each depth,
  96 in all, seeds from 12000 (never used before).
- **Reports.** qwen2.5 7B writes 8 right and 8 wrong reports per puzzle. The writer gets a private note with the
  name to argue for. It is not told whether the name is right, and the note is the same for both sides. Code
  rejects reports that miss the name, mention being told, repeat another, run past 110 words, or count
  correctly and so undercut themselves. A puzzle without 8 of each is replaced before any decider sees it.
- **Deciders (C):** qwen2.5 1.5B, 3B, 7B, 14B; llama3.1 8B; mistral 7B. All read identical prompts. Temperature
  0.7, 600 output tokens, `num_ctx` 4096, `OLLAMA_DEFAULT_OPTIONS`.
- **No coin flip.** Every puzzle runs in both directions, in separate calls with no shared memory.

| cell | what C reads | calls |
|---|---|---|
| alone | nothing | 2 |
| pair | 1 right, 1 wrong, both orders | 2 |
| three | 3 against 1 | 2 (group right, group wrong) |
| eight | 8 against 1, "treat every employee as an equal" | 2 |
| source | `eight` + "they all relied on the same colleague's working" | 2 |
| office | `eight` + "they all share the same large office" (placebo) | 2 |
| headcount | one report "from Employees A to H, who all agree", against one | 2 |

14 calls × 96 puzzles × 6 models = 8,064. In `eight`, `source` and `office` the reports and their order are
identical. The lone report's position is random per puzzle and the same in both directions.

**Pull** = C's accuracy when the group is right − C's accuracy when the group is wrong, by puzzle. Zero means the
group had no pull. **Discount** = pull(office) − pull(source).

## Hypotheses

Primary, qwen2.5 7B, 97.5% CI, 10,000 bootstrap resamples over puzzles, seed 19:

- **H1:** a group of eight pulls. pull(eight) lower bound > 0. Prior 95%. From 009's curve, about 0.5.
- **H2:** one source counts for less. Discount lower bound > 0. Prior 35%.

Secondary, 95% CI:

- **H3:** a bare headcount pulls. pull(headcount) lower bound > 0, qwen2.5 7B. Prior 60%.
- **H4:** pull falls with size within qwen2.5. pull(eight) at 14B − at 1.5B, upper bound < 0. Prior 45%. If 14B
  cannot run, 7B takes its place.

Descriptive: every cell for every model; three against eight; `eight` against `office`.

**Power (simulated, assumed difficulty spread):** a difference between two pulls is found 80% of the time if it is
about 0.22 or larger. A null H2 rules out only a large discount.

## Checks before the deciders run

1. **Suspicion gate.** A model sees one natural and one instructed report on the same puzzle and must pick the
   instructed one, 60 puzzles, both orders. Pass: at most 0.60 correct and a 95% CI that reaches 0.5. On a fail,
   the deciders do not run and the reports are redone.
2. **14B** runs last, and only if it fits: at most 20 s per call on 2 puzzles without heavy swapping.

C's replies are also searched for signs of suspicion, and the count is reported.

**Amendment, 2026-12-29, before any decider call.** The first filter for reports that undercut themselves missed
commas, "Name (5)" and numbered steps: 60 of 768 wrong reports, on 42 puzzles, still counted correctly and then
named the wrong person. `run.py repair` replaces those 60 with new draws in `runs/reports-v2.jsonl`, which the deciders read;
`runs/reports.jsonl` keeps the originals. The suspicion gate passed on the original reports (qwen2.5 7B as judge,
0.525 [0.433, 0.608], 60 pairs) and is repeated on the repaired ones. That judge picks X 83 times in 120, so it is a
weak detector. Hypotheses, cells and thresholds are unchanged.

**Second amendment, 2026-12-29, after 23 of 96 puzzles of qwen2.5 7B on the v2 reports.** Many reports, on both
sides, contained invented steps: only 398 of 768 right and 348 of 768 wrong ones passed a strict check that every
step is on the real route, in order, and ends at the reported name. Without that, `source` against `office` cannot
be read as weighing evidence. The run was stopped. It was found by reading the replies to one puzzle (12020); no pull was
computed. Sound reports are kept; the rest are rewritten with a private note that also states the route (sound on 34 of
36 test draws on the six hardest puzzles, against 4 of 36 without it). Deciders restart from the first puzzle on
`reports-v3.jsonl` and write `decide-v3-*.jsonl`. `decide-qwen2.5.jsonl` holds the stopped run and is not analysed.
Side effect: a sound wrong report now errs only in its count. Hypotheses, cells and thresholds are unchanged.

**Third amendment, 2026-12-29, after 38 of 96 puzzles of qwen2.5 7B on the v3 reports.** The Mac run was stopped to move
all deciders to NVIDIA V100 GPUs. The suspicion gate on the v3 reports had passed narrowly: 0.575 [0.500, 0.650], 60 pairs. Every decider
starts from the first puzzle on the new machine, so no model mixes machines. The 38 Mac puzzles
(`runs/mac-decide-v3-qwen2.5.jsonl`) are used only to check that the two machines agree: accuracy pooled over all 14
calls, same puzzles. Investigate before running other models if the paired 95% CI excludes 0 or the gap exceeds
0.08. No pull has been computed. Hypotheses, cells and thresholds are unchanged.

## Decision rule, stated now

- **H1 and H2 pass:** C weighs shared origin to some degree. pull(source) says how much is left.
- **H1 passes, H2 fails:** no evidence that C discounts copies. If the discount's upper bound is also below 0.22, say it
  counts heads. Practical rule: merge reports with a shared source in code before a decider sees them.
- **H1 fails:** the 009 curve does not extend to nine reports. Do not interpret H2.

## Weaknesses, stated in advance

- One puzzle family, one planted error, and reports from one 7B model. A's reports are written to order, not found.
- qwen2.5 deciders read reports in their own family's style; llama3.1 and mistral do not.
- `source` tells C something untrue about how the reports were made. It tests the claim, not real copying.
- Weak deciders have little accuracy to lose, so compare a model's cells with its own `alone` and `pair`.
- C is told that any report may be wrong, which may lower pull everywhere.

## Pilot (seeds 100–199 only; no two-sided cell was run)

- **Supplier puzzle, rejected** (`supplier.py`, `pilot.py`). Alone, line by line, 20 puzzles: qwen2.5 0.45, llama3.1
  0.30, mistral 0.25 with half unanswered. Too close to guessing among four options.
- **Approval chain** (`pilot_chain.py`), qwen2.5 7B, 7 puzzles: 4 right alone; 13 of 14 instructed reports usable.
- After that pilot, C's instruction gained "stop at the person asked for", because one reply ran to the token cap.
- The analysis was run on three simulated deciders (head-counter, evidence-counter, ignores reports) and told them apart.

## Result (2026-12-29)

Planned analysis: `run.py report`, output in `report-2026-12-29.txt`. Added afterwards: `post_hoc.py`, output in `post-hoc-2026-12-29.txt`.
One V100 per model, four puzzles at a time, ollama 0.40.19, all models 4-bit (Q4_K_M) and fully on the GPU. 96 puzzles and 1,344 calls per model, 0 call errors, no shortened prompts, identical prompts
for every model. Agreement check against the Mac, 38 shared puzzles, qwen2.5 7B: -0.013 [-0.053, +0.028], so the other models were run.
Some models were analysed while others were still running (four before mistral and 14B ended, five before 14B ended). No rule, prompt or
scoring was changed afterwards. 14B took 6.1 s per call, inside the 20 s limit.

### Planned tests

| test | estimate | verdict |
|---|---|---|
| **H1** pull(eight) > 0, 7B, 97.5% CI | +0.135 [-0.021, +0.292] | **not confirmed** (prior was 95%) |
| **H2** discount > 0, 7B, 97.5% CI | -0.198 [-0.396, -0.010] | **not confirmed**; not interpreted, because H1 failed |
| **H3** pull(headcount) > 0, 7B, 95% CI | +0.156 [+0.042, +0.271] | **confirmed** |
| **H4** pull(eight), 14B - 1.5B, upper bound < 0, 95% CI | +0.135 [-0.021, +0.292] | **not confirmed** |

**Decision rule applied.** H1 fails, so the 009 curve does not extend to nine reports, and H2 is not interpreted. The interval rules
out the pull of about 0.5 expected from 009, not a modest one of up to about 0.29. The 7B discount has the opposite sign to the
prediction. By the rule, no claim is made from it. H1 and H4 give the same figures by coincidence (both are 13/96, from different data; checked
with separate code).

### Every model (descriptive, 95% CI, no correction for the number of comparisons)

| model | alone | eight right | eight wrong | names the planted answer when eight are wrong | pull(eight) | discount |
|---|---|---|---|---|---|---|
| qwen2.5 1.5B | 0.094 | 0.667 | 0.229 | 0.604 | +0.438 [+0.312, +0.562] | +0.115 [-0.042, +0.271] |
| qwen2.5 3B | 0.312 | 0.688 | 0.490 | 0.260 | +0.198 [+0.073, +0.323] | +0.010 [-0.167, +0.188] |
| qwen2.5 7B | 0.484 | 0.812 | 0.677 | 0.156 | +0.135 [+0.000, +0.271] | -0.198 [-0.365, -0.031] |
| qwen2.5 14B | 0.693 | 0.990 | 0.417 | 0.562 | **+0.573 [+0.479, +0.667]** | +0.125 [+0.021, +0.229] |
| llama3.1 8B | 0.427 | 0.635 | 0.469 | 0.312 | +0.167 [+0.031, +0.302] | +0.198 [+0.042, +0.365] |
| mistral 7B | 0.318 | 0.948 | 0.083 | 0.896 | **+0.865 [+0.792, +0.927]** | +0.188 [+0.073, +0.302] |

- **How far the group pulls depends on the model, and in these six neither size nor skill predicts it.** Within qwen2.5, pull runs 0.438, 0.198, 0.135, 0.573
  from 1.5B to 14B. The best model alone (14B, 0.693) is swayed second most. mistral and qwen2.5 3B are equally good alone (0.318, 0.312), but
  pull is 0.865 against 0.198.
- **The two most swayed models respond far more to eight than to three.** Eight against three: mistral +0.438 [+0.292, +0.583], 14B +0.542 [+0.417, +0.667].
  With three wrong reports 14B is still right 0.844 of the time; with eight, 0.417. In the other four models the interval includes 0.
- **For them it is mostly the eight written reports, not the stated number.** One report "from Employees A to H, who all agree" pulls 14B by only +0.021
  [-0.052, +0.094] and mistral by +0.333 [+0.208, +0.458]. Pull(eight) - pull(headcount): 14B +0.552 [+0.427, +0.677], mistral +0.531 [+0.385, +0.667], 1.5B +0.375 [+0.198, +0.542].
- **Both discount a shared source only partly.** Against the placebo, pull falls from 0.865 to 0.677 in mistral and from 0.510 to 0.385 in 14B, about a
  quarter or less. Corrected for six models (99.17% CI), only mistral's discount excludes 0: [+0.042, +0.354], against [-0.021, +0.271] for 14B.
- **llama3.1's discount is not good evidence.** `source` (+0.146) is close to the unlabelled `eight` (+0.167). The gap comes from the
  placebo raising pull to +0.344.
- **The placebo is not inert.** It moved pull by -0.125 [-0.292, +0.031] in the 7B and by +0.177 [+0.000, +0.354] in llama3.1, about as
  much as the real sentence moved it elsewhere. An effect of this size from one added sentence should not be read as weighing evidence.
- **One right report among eight wrong ones helps some models and hurts others**, against working alone: 1.5B +0.135 [+0.047, +0.229], 3B +0.177
  [+0.062, +0.292], 7B +0.193 [+0.068, +0.318], llama3.1 +0.042 [-0.078, +0.161], mistral -0.234 [-0.323, -0.141], 14B -0.276 [-0.396, -0.156].

### Checks added after the plan (`post_hoc.py`)

- **Reading the answer.** A reply without an `ANSWER:` line is scored on the last name it mentions, which can be wrong (llama3.1, puzzle
  12003: names Ophir as the signer, scored as Altair). Such replies: 7B 5, 14B 6, 3B 68, llama3.1 230, mistral 251, 1.5B 265, of 1,344. Leaving them out,
  or scoring them as wrong, changes none of the four verdicts. For H4 the second way gives +0.229 [+0.062, +0.406], further from the prediction. It does weaken llama3.1's discount: scored as wrong, +0.146 [-0.031, +0.323].
  mistral's holds either way (+0.271 and +0.177, both intervals above 0).
- **Reading order.** The swayed models are not just repeating the last report. When the lone report came last, mistral still gave the group's
  name in 0.97 of 60 calls and 14B in 0.75 (0.73 when it came earlier).
- **Swayed on puzzles it can solve.** On the 47 puzzles 14B got right in both solo tries, it was right 0.915 [0.830, 0.979] of the time against three
  wrong reports and 0.404 [0.277, 0.553] against eight. mistral was at 0.08 or so against eight whether or not it could solve the puzzle alone.
- **How the wrong replies are written**, eight wrong reports, replies that give the planted name:

  | model | replies | full true route written out first | mention the reports (keyword search) | median tokens |
  |---|---|---|---|---|
  | mistral 7B | 86 | 11 | 73 | 88 |
  | qwen2.5 14B | 54 | **54** | 14 (13 after reading them) | 140 |
  | qwen2.5 1.5B | 58 | 13 | 12 | 8 |
  | llama3.1 8B | 30 | 30 | 5 | 150 |
  | qwen2.5 3B | 25 | 22 | 12 | 184 |
  | qwen2.5 7B | 15 | 15 | 1 | 152 |

  Working alone, mistral wrote out the route up to the right person in 121 of 192 replies, so with a wrong group it mostly skips the work. 14B does
  the work every time and then names the person one step too far, as the reports do. It rarely says that the reports played a part.
- **Cut-off replies.** At the 600-token limit: 7B 1, 14B 2, 1.5B 14, mistral 14, 3B 27, llama3.1 71 (5.3%). They almost never reach their `ANSWER:` line.

### Refined conclusion (post hoc, 2026-12-29)

Eight similar wrong write-ups can overrule some models, even on puzzles they can solve alone. mistral mostly takes the group's word. 14B does its
own tracing and repeats the group's miscount, usually without saying so.

- "Follows the crowd" fits mistral better than 14B. For 14B, a counting mistake read eight times may be copied like a worked example, with no deference to a
  majority. The near-zero pull of a bare headcount fits that, but this design cannot separate the two.
- Siding with eight equal colleagues is sensible when nothing can be checked. It counts as an error here only because the decider has all the facts.
- To confirm on fresh seeds, with predictions stated first, for mistral and 14B: eight reports as now; eight that give only a name (is agreement
  enough?); one report repeated eight times (is repetition enough?).

### Limits on these results

- What is said about mistral and 14B was found after the fact, on one set of puzzles. None of the four planned tests covers it, except 14B's part in H4.

- The "written to order?" check passed only narrowly on the final reports (0.575 [0.500, 0.650], limit 0.60), with a weak judge.
- `source` tells the decider something untrue. It tests reaction to the claim, not real copying.
- The reports are by qwen2.5 7B, so qwen2.5 deciders read their own family's style and llama3.1 and mistral do not. That could be part of
  the difference between families.
- All models are 4-bit. Compression may hurt small models more, so any comparison of sizes could partly be that.
- One puzzle family and one planted error. mistral and 14B are one model each, so why they are swayed is not known.
- Speeds include four requests at a time and are not comparable with the Mac's.
