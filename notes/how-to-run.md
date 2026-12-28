# How to run or change an experiment

Short version of `CLAUDE.md`. Up: `INDEX.md`.

## Before running

1. Search prior work and write a `## Prior work` section.
2. Write hypotheses, sample size and decision rule in the experiment's README. Commit them before
   any model call.
3. State a prediction that could fail. Its range must exclude the rival prediction.
4. Smoke-test on tasks outside the sample.

## Code

- Get models through `lib/models.py`, tasks through `lib/tasks.py`, and write traces with
  `lib/trace.py`. Do not call a vendor SDK directly.
- Save full prompts and replies as JSONL. Never edit a past run.
- Reuse stored traces before making new calls.

## Scoring traps

- Compute the right answer from `seed` and `config.difficulty`. Never read it from `outcome`: on
  vote and deliberation records that is the system's own answer.
- Compare "revised" answers with a fresh redraw, not only with the first answer. Otherwise
  regression to the mean looks like an effect (see 010).
- Use paired, task-level bootstrap intervals. Report n. Two unpaired runs of about 195 tasks differ
  by up to 0.063 from noise alone.

## Model traps

- ollama serves 4,096 tokens unless you pass `num_ctx`. Prompts that are too long raise an error.
- Keep the default sampler options in `lib/models.py`. Without the 1.1 repeat penalty qwen2.5 loses
  about 0.13 to 0.16 (see 013).
- The machine has 16 GB of memory and one GPU. Run local calls one at a time; expect 5 to 8 s each.

## Seeds

- 5000-5194: development. Used by most experiments.
- 9000-9079, 9100-9299: held out, now used.
- 9080-9099, 9300-9399: still unused. Only for confirming a rule found elsewhere.
- Files under `results/preshortcutfix/`, and four other old probe files named in `CLAUDE.md`, come
  from a broken task generator. Do not compare with them.

## After running

1. Add the result to the README. Do not rewrite the hypotheses.
2. Update the experiment's `SUMMARY.md`, including "Do not claim".
3. Run `uv run lib/build_index.py`. It rebuilds `topics/` and checks page sizes and links.
