# 015: Replication of 014 at depth 16

Topics: runtime
Status: complete, 2026-12-06; topic closed
Question: Does the repeat penalty reduce accuracy at depth 16?
Answer: No. On minus off was +0.087 [-0.007, +0.180]. Keep the penalty on by default.

## Key numbers
- 0.59 with the penalty, 0.51 without, 150 tasks.
- Pooled with 014: +0.025.

## Do not claim
- That the penalty helps at depth 16: the interval includes zero.
- Anything about depth 20: only 5 tasks ran.

## Setup
- qwen2.5, seeds 9150-9299, temperature 0; stopped after 310 of 600 calls, once depth 16 was finished.

## More detail
- `README.md`
