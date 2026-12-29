# agent_playground

A long-term scratchpad for empirical work on agentic systems: testing agent
configurations, analyzing and building benchmarks, and pushing on novel ideas
about how agents perform best in workflows. Not a product. Started 2026-08-29.

## Layout

- `INDEX.md` — start here for findings. Then `topics/` (generated), then each experiment's `SUMMARY.md`,
  then its README. Read only as far down as the question needs.
- `experiments/` — one directory per experiment, named `NNN-slug/` (e.g. `001-role-specialization/`).
  Each contains `README.md` (hypothesis, method, result), the code, and a `runs/` dir.
- `benchmarks/` — benchmark harnesses and analyses of existing suites (SWE-bench, GAIA, τ-bench, etc.).
- `lib/` — shared, provider-agnostic code. Model access goes through one adapter layer here.
- `notes/` — ideas, theory, reading notes, open questions. Speculation is welcome and belongs here.
- `results/` — raw run artifacts (JSONL traces, metrics). Append-only; never edit a past run in place.

## Conventions

- **Every experiment states a hypothesis before it runs.** A README with only results is a log, not an experiment.
- **Date everything.** Absolute dates, not "last week". Model capabilities move; an undated result is unreadable in six months.
- **Traces are the primary artifact.** Log full request/response traces to `results/` as JSONL so a run can be
  re-analyzed without re-paying for it. Prefer replay over re-run.
- **Provider-agnostic by default.** No vendor SDK calls scattered through experiment code — go through `lib/`.
- **Small N, stated.** Report n and variance. A single run of an agent config is an anecdote.
- **Check a stored baseline's provenance before reusing it.** `f035461` (2026-08-30) fixed a
  shortcut in `multi_hop` where the gold answer was the graph root, so "walk up until you cannot"
  scored ~1.00 without counting a hop. It quarantined two probes into `results/preshortcutfix/`
  and missed four: `probe_distractor_load.jsonl` (250 rows), `probe_variance_floor.jsonl` (240),
  `probe_name_scramble.jsonl` (120), `probe_order_sensitivity.jsonl` (120). These are pre-fix and
  their accuracies are not comparable to anything run after. Signature: post-fix `multi_hop`
  records carry an `above` key in `config.difficulty`; pre-fix records do not.
- **The noise floor is 0.031 SD on an A/B gap, not "0.050".** The 0.050 cited by 001–010 came
  from `probe_variance_floor.jsonl` — pre-fix, depth 3, n=60, and a single max-gap rather than a
  standard error. Rebuilt 2026-11-29 from 15 post-fix draws × 195 tasks
  (`tests/noise_floor_from_draws.py` → `results/noise_floor_from_draws-2026-11-29.txt`):
  run-to-run SD **0.022** (B1n) / **0.020** (bare); SD of a same-task A/B gap **0.031**, so a
  2σ unpaired gap is **0.063**. 0.050 was ~20% too lenient. Prefer a paired task-level
  bootstrap CI over any fixed floor.
- **Never score against `outcome`.** On aggregate records (vote, deliberate) it is the system's
  answer, not gold. Regenerate gold from `seed` + `config.difficulty`. This is how 010 was wrong
  for 11 weeks (corrected 2026-11-29).
- **Search prior work before pre-registering.** Every experiment README gets a `## Prior work`
  section, written before the hypotheses, citing what is already published on the question.
  The 2026-11-29 audit found 001–010 largely re-derive 2023–26 multi-agent-debate results
  (arXiv:2310.01798, 2502.08788, 2502.00674, 2407.21787, 2509.05396, 2504.05047, 2605.09618).
  An experiment that only replicates should say so and justify itself as a replication.
- **Confirm post-hoc rules on fresh seeds.** Seeds 5000–5194 have been reused by every
  experiment since 001 and every rule found by inspection was found on them. Held-out
  confirmation seeds are `9000–9399` (locked 2026-11-29); do not explore on them. As of 2026-12-28
  only `9080–9099` and `9300–9399` are unused (013, 014 and 015 used the rest).
- **Every experiment has a `SUMMARY.md`**, one page, current findings only, with a "Do not claim"
  section. After changing one, run `uv run lib/build_index.py`.

## Constraints

- Machine: MacBook Pro 14" M1 Pro, 16 GB unified memory. MPS, not CUDA. Local models cap out around 7B–14B quantized.
- Claude access is via a Pro subscription (usage-limited) — design for small, replayable sweeps rather than large fan-outs.
- Model scope is **not** Claude-only: use whichever accessible model fits the role, and say why.
- **Context is served at 4096 tokens unless you ask for more.** ollama 0.30.10 ignores the model
  card and defaults `num_ctx` to 4096 — llama3.1 advertises 131,072 and is served at 1/32 of it
  (measured 2026-09-21). No result before that date was affected: the largest local prompt on
  file is 1,307 tokens. Any experiment that varies or depends on context **must** pass `num_ctx`
  through `lib.models.Ollama` and record it in `config`.
- **ollama is 0.40.19 since 2026-11-30** (upgraded from 0.30.10). Default context is still
  4096. Speed for qwen2.5 is unchanged. **It dropped the default `repeat_penalty 1.1`**
  (found 2026-12-04, 013), which cost qwen2.5 **−0.156** on multi_hop depth 4 at temperature
  0.7 and is why temperature-0 outputs changed. `lib.models.Ollama` now sends 0.30.10's
  values by default (`OLLAMA_DEFAULT_OPTIONS`: repeat_penalty 1.1, repeat_last_n 64, top_k 40,
  top_p 0.9), which restores accuracy and 9/10 greedy texts; traces record
  `env.ollama` and `env.ollama_default_options`. Pass `options={}` to get the server's own
  defaults. After any runtime upgrade, re-run a stored cell on the same seeds and check
  accuracy, not only speed. See `notes/2026-12-04-ollama-repeat-penalty.md`. Over-long prompts were silently truncated (to
  num_ctx−1 on 0.30.10, ~num_ctx/2 on 0.40.19); `lib.models.Ollama` now sends
  `truncate: false`, so overflow is an error. graphwalks prompts run 1.3 chars/token (hex
  node IDs) — up to 11,243 tokens — so that family needs `num_ctx=16384`.
- **Efficiency benchmarking lives in `../llm-efficiency`** (created 2026-11-30): speed,
  memory and KLD per model × quant × runtime. Agent-task quality under compression stays here.
- **The practical context ceiling is ~32k, set by memory, not by the model card.** llama3.1's KV
  cache measured 128 KiB/token, so its 131k window extrapolates to ~16 GiB on a 16 GB machine.
  qwen2.5 at `num_ctx=32768` is 6.4 GB resident vs 5.3 GB at 4096, allocated at load. Reserving a
  window is cheap; filling it is not — prefill runs ~190s at 30k tokens (`experiments/012-context-length/`).

## Currently available models (verified 2026-08-30)

- Claude, via Claude Code itself (Opus 5.6 / Sonnet 5.6 / Haiku 5.5, updated 2026-12-28 from
  session logs) — subscription-metered.
- Local via `ollama`: `qwen2.5:latest` (7B), `llama3.1:latest` (8B), `mistral:7b`. ~13.3 GB on disk.
- No third-party API keys are set in the environment. Adding Groq/Google AI Studio/Cohere keys
  costs $0 and no card, and would widen the roster to genuinely independent families.

**Measured solo accuracy** on `multi_hop` depth 4, bare prompt, n=195 (2026-08-30):
qwen2.5 **0.51**, llama3.1 **0.22**, mistral:7b **0.18**. Two consequences, both learned the
expensive way in `experiments/003-mixed-panel/`:

- **Do not treat the local models as a peer panel.** A vote among them lands *below* qwen2.5
  alone (0.43, p=0.007) because two of three sit under the Condorcet competence threshold.
- **Size is not capability.** llama3.1 8B is the largest local model and the second weakest.
  Match panels on measured accuracy, never on parameter count.

Every figure above is on the bare prompt, which `experiments/001-deliberation/` arm B showed is
worth **0.21** to a single call. Solo rates are floors, not ceilings.

## Tooling

`uv` (preferred for Python), Python 3.14, node/npm, docker, ollama, git.
GitHub: `git@github.com:rabidlego25/agent_playground.git` (public, branch `main`).

## Writing style (assistant output and notes)

Optimise for information per token, not for looking thorough. Length is not the target — a long
argument that is all load-bearing is fine; a short one padded with rhetoric is not.

**Cut:**
- Bolded lead-ins on every paragraph. Bold is navigation in a long answer, not decoration.
- Aphorisms and punchy closers. They make a weak claim sound settled. If a compression is genuinely
  reusable it belongs in `notes/`, not in chat.
- Restating or complimenting the question before answering it ("that's a sharper idea than it
  sounds", "your instinct is right").
- Triads padded to three items when there are two.
- Narrating reasoning that was not asked for. The conclusion is the product; the path usually isn't.
- Status lines appended reflexively when nothing has changed.

**Prefer:**
- The answer in the first sentence.
- A number, date, or `file:line` instead of an adjective.
- "I don't know" in one sentence, not a framed paragraph of hedging.
- Stating disagreement flat rather than sandwiching it.
- Unverified claims marked as unverified, with what would verify them.

**Why this is a project convention and not a preference:** the failure mode this guards against is the
same one that produced the oracle bug (see `notes/2026-08-29-oracle-format-confound.md`) — output that
is confident, well-formatted, plausible, and wrong. Rhetorical polish raises the cost of catching that.
Whether it *actually* does is testable; see `experiments/002-rhetoric-vs-information/`.
