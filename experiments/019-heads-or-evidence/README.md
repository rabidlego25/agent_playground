# 019 — Does the decider count heads or evidence?

**Status:** pre-registered 2026-12-29, before any main-run call. Pilot calls only so far (below).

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
