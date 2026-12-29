# 004: Does voting still help once the prompt is good?

Topics: sampling, peers
Status: complete, 2026-09-01
Question: Does the gain from voting survive on the step-by-step prompt?
Answer: Yes, and it grows. One sample 0.67, vote of 7: 0.86. Errors became more independent, not less. Deliberation on the same prompt scored 0.71 for more tokens.

## Key numbers
- Vote of 1 / 3 / 5 / 7: 0.67 / 0.74 / 0.83 / 0.86.
- Chance that a second answer repeats a wrong first one: 0.339 on the bare prompt, 0.239 on this one.
- Deliberation (3 agents, 1 round): 0.71 for 463,330 tokens, against 386,371 for the vote of 7 (p<0.0001).

## Do not claim
- That reading peers damaged answers: compared with a fresh redraw it changed accuracy by -0.009 [-0.059, +0.039]. It cost tokens and did not help.
- That the prompt helps every model (see 005).

## Setup
- qwen2.5 7B, `multi_hop` depth 4, 195 tasks (seeds 5000-5194), temperature 0.7.
- B1n step-by-step prompt.

## More detail
- `README.md`
- 006 extends the vote to 15
