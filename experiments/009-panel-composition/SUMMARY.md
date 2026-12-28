# 009: Is it the number or the share of right peers?

Topics: peers
Status: complete, 2026-09-11
Question: Is the effect of peers set by how many are right, or by the fraction that are right?
Answer: By the fraction. One right peer of two is neutral (-0.011); one of three hurts (-0.132). One curve predicts all eight conditions of 008 and 009 to within 0.034.

## Key numbers
- Change against solo by fraction right: 0: -0.45, 1/3: -0.13, 1/2: -0.01, 2/3: +0.16, 1: about +0.19.
- Raising mean peer accuracy from 0.33 to 0.67 with the best peer held perfect: +0.209 (p=0.0002).

## Do not claim
- That fraction was the prediction: it was found after the data. It needs a test with five peers, where fraction and margin differ.
- That one strong member protects a weak panel.

## Setup
- Same 139 tasks as 008, three peers, qwen2.5.

## More detail
- `README.md`
- 017 uses this curve to predict swarms
