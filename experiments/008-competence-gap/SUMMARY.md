# 008: Do weaker peers do more harm?

Topics: peers
Status: complete, 2026-09-11
Question: Does the effect of reading peers depend on how accurate the peers are?
Answer: Yes, strongly. Accuracy after reading two peers ran from 0.83 when both were right to about 0.20 when both were wrong. No separate effect of model family was needed.

## Key numbers
- Change against solo (0.647) as peer accuracy falls 1.00 / 0.80 / 0.65 / 0.40 / 0.15: +0.180 / +0.101 / +0.065 / -0.115 / -0.360.
- By number of right peers out of two: 0: -0.448, 1: -0.011, 2: +0.202.

## Do not claim
- 'One correct peer is enough'. 009 refuted it.
- That agents revised their own answer. Agents never saw their own first answer, so 'changed its mind' means 'answered again' (see 010). The peer effect itself is sound, because peers were assigned.

## Setup
- qwen2.5, 139 tasks that had both right and wrong stored answers; peers are qwen2.5's own stored answers.

## More detail
- `README.md`
- 009 for three peers
