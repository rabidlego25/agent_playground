# 013: Can a filter pick the right sample?

Topics: sampling, runtime
Status: complete, 2026-12-04; confirmed on fresh tasks
Question: Does dropping samples whose own steps do not lead to their answer improve a vote?
Answer: Yes, modestly: +0.085 [+0.033, +0.146] for a vote of 3 (0.700 to 0.785, where 0.800 was the most possible). It made no task worse.

## Key numbers
- Rejects 0.758 of wrong samples and 0.013 of right ones.
- Without ollama's old repeat penalty the gain looked like +0.273, because the model miscounted more.
- That penalty is worth +0.133 [+0.050, +0.217] to qwen2.5 on these tasks.

## Do not claim
- +0.273 as the filter's effect.
- That the method is new (arXiv:2402.03686) or general: the parser only reads `multi_hop` answers.

## Setup
- qwen2.5, 80 fresh tasks (seeds 9000-9079), depth 4, B1n prompt.

## More detail
- `README.md`
