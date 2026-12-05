# The ollama upgrade removed a repeat penalty worth ~0.16 to qwen2.5

**2026-12-04, from 013's post-hoc diagnostics.** ollama 0.30.10 applied `repeat_penalty 1.1`
(`repeat_last_n 64`) by default. 0.40.19, installed 2026-11-30, behaves as `repeat_penalty 1.0`.
`lib.models.Ollama` sent neither, so the change was silent. On `multi_hop` depth 4, B1n prompt,
temperature 0.7, it cost qwen2.5 **−0.156** solo accuracy, 95% CI [−0.278, −0.033], on the same
30 tasks and sample seeds. Pinning the old options restores it.

## Evidence

| test | n | result |
|---|---|---|
| prompt tokens, old vs new | 30 tasks | identical on all 30: template and tokenisation unchanged |
| temp 0.7 solo, server defaults vs stored | 30 tasks × 3 | 0.689 → 0.533 |
| temp 0 replay, server defaults | 50 prompts | 1/50 texts identical; 0.600 → 0.500 (CI [−0.260, +0.060]); output 120 → 93 tokens |
| temp 0, `repeat_penalty 1.0` | 10 prompts | 0/10 identical |
| temp 0, `repeat_penalty 1.1, repeat_last_n 64` | 10 prompts | **9/10 identical** |
| temp 0.7 solo, those options pinned | 30 tasks × 3 | **0.733** vs stored 0.689 (+0.044, CI [−0.056, +0.144]) |
| held-out 9000–9079, pinned vs server defaults | 80 tasks × 3 | **0.621 vs 0.487 (+0.133, CI [+0.050, +0.217])** |

Greedy output changing ruled out top_k/top_p, which cannot move an argmax. The repeat penalty
acts on logits before the argmax, so it can. Adding `top_k 40, top_p 0.9` changed nothing at
temperature 0. Whether they also changed default at 0.7 is not separately tested; the pinned run
sent all four.

Code and traces: `experiments/013-consistency-filter/` — `run.py diag`, `run.py diag_pinned`,
`diag_temp0.py run|variants`. Each was committed before it ran.

## What it affects

- **In this repo, only 013.** It is the only ollama trace written after 2026-11-30, checked by
  record timestamps. 013's held-out baseline (0.487) ran without the penalty.
- **Every stored qwen, llama3.1 and mistral result was produced with the penalty on.** A new
  local run is comparable to them only if it sends the same options. Measured for qwen2.5 only;
  llama and mistral are assumed, not tested.
- `../llm-efficiency` has post-upgrade traces. It measures speed, where a logit penalty should
  cost little, but its quality or KLD numbers, if any were taken after 2026-11-30, are not checked.

## Two lessons

- **Server defaults are part of the experimental configuration.** The 2026-11-30 upgrade
  check measured speed and noticed that temperature-0 outputs changed, but nobody measured
  accuracy. A version bump needs a same-seed accuracy check against a stored cell, not
  only a speed check. The 30-task diagnostic in 013 takes about 7 minutes.
- **A sampling knob nobody chose was worth as much as a prompt change.** 001 found B1n worth
  0.21 to a single call; the repeat penalty is worth ~0.16–0.20 on the same task. Plausible
  mechanism (unverified): the dominant error is a miscounted hop, and penalising repeated
  tokens discourages re-listing the chain. Testable by classifying wrong draws by error type
  with and without the penalty, from traces already on disk.

## Open

- ~~Should `lib.models.Ollama` send the old options by default?~~ **Decided 2026-12-04: yes.**
  `OLLAMA_DEFAULT_OPTIONS` (repeat_penalty 1.1, repeat_last_n 64, top_k 40, top_p 0.9) is sent
  unless an experiment passes `options=`, and every trace records it in
  `env.ollama_default_options`. Whether 0.40.19 also changed top_k/top_p is untested.
- ~~Is the penalty's effect specific to chain-listing tasks, or general? A depth sweep would say.~~
  **Tested 2026-12-05/06 (014, 015):** no cost at long chains. 014's depth-16 −0.16 did not
  replicate; 015 found +0.087 [−0.007, +0.180] at depth 16, n=150. Whether the gain is
  general beyond `multi_hop` is untested.
