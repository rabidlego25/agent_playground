# 014: Does the repeat penalty hurt long chains?

Topics: runtime
Status: complete, 2026-12-05; did not replicate
Question: Does ollama's repeat penalty help short chains and hurt long ones?
Answer: No good evidence. It looked harmful at depth 16 (-0.16), but 015 repeated that cell with three times the tasks and found +0.087.

## Key numbers
- Penalty on minus off at depth 2 / 4 / 8 / 12 / 16: +0.02 / +0.12 / -0.14 / +0.10 / -0.16.

## Do not claim
- The -0.16. It was one cell of five with alternating signs.
- That deeper chains are always harder: accuracy was not monotone in depth.

## Setup
- qwen2.5, 50 tasks per depth (seeds 9100-9149), temperature 0.

## More detail
- `README.md`
- 015 for the replication
