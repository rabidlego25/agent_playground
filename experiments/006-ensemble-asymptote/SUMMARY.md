# 006: How far does voting go?

Topics: sampling
Status: complete, 2026-09-10
Question: Where does accuracy level off as more samples vote?
Answer: At about 0.88. Gains stop being significant after 5 samples. The right answer is among 15 samples on 0.979 of tasks, so choosing the answer is the bottleneck, not sampling.

## Key numbers
- Vote of 5: 0.831 for 276,012 tokens. Vote of 15: 0.877 for 828,464 tokens.
- Gap between 'right answer present' and 'vote picks it': 0.102.

## Do not claim
- That the forecast was tested: the predicted band [0.86, 0.93] also contained the rival prediction, 0.862.
- That 0.88 is a limit for other models, prompts or tasks.

## Setup
- qwen2.5 7B, `multi_hop` depth 4, 195 tasks (seeds 5000-5194), temperature 0.7.
- B1n prompt, 15 samples per task (7 from 004, 8 new).

## More detail
- `README.md`
- 013 closes most of the gap with a filter
