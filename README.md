# agent_playground

An ongoing lab for agentic systems — configurations, workflows, benchmarks, evaluation methods.
Reproducible, provider-agnostic, and designed to accumulate rather than conclude.

Agentic infrastructure is permanent; the models are not. This repo exists to build up durable
evidence about how agents actually behave in workflows, across whatever models happen to be
current. There is no roadmap and no end state. The unit of progress is a dated experiment with a
stated hypothesis and a trace someone else could re-analyze.

## Finding a result

Start at [`INDEX.md`](INDEX.md). Each level is small enough for a model with a 4,096-token window,
and says where to go next:

`INDEX.md` → `topics/<topic>.md` → `experiments/NNN-*/SUMMARY.md` → `experiments/NNN-*/README.md`

`SUMMARY.md` is the one hand-written source for what an experiment found. `topics/` is generated
from it by `uv run lib/build_index.py`, which also checks page sizes and links. The former table and
status narrative are in [`notes/2026-12-28-readme-history.md`](notes/2026-12-28-readme-history.md).

## How work here is done

- **State the hypothesis before the run.** A README with only results is a log, not an experiment.
- **The trace is the artifact.** Every run appends a step-level JSONL episode to `results/`, so a
  finding can be re-analyzed without re-paying for it. Prefer replay over re-run.
- **Generate tasks, don't collect them.** Procedural generation with programmatic oracles buys
  contamination resistance, a difficulty knob, and unlimited n at zero token cost.
- **Report n and variance.** A single run of a stochastic agent configuration is an anecdote.
- **Date everything, absolutely.** Model capabilities move; an undated result is unreadable later.
- **Stay provider-agnostic.** Model access goes through one adapter in `lib/`, never vendor calls
  scattered through experiment code.

## Layout

```
INDEX.md      start here: which page answers which question
topics/       every experiment by topic, one answer each (generated)
experiments/   one dir per experiment: NNN-slug/ with hypothesis, code, runs,
               and SUMMARY.md, a one-page result
benchmarks/    harnesses for and analyses of existing suites
lib/           shared code — model adapters, task generators, trace schema
notes/         ideas, theory, open questions, decision records
results/       raw run artifacts, append-only
```

`CLAUDE.md` holds the working conventions and current environment constraints.
`notes/open-questions.md` is the running list of things worth attacking.
