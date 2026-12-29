# 018: When can a local answer be accepted without asking Claude?

Topics: sampling, splitting
Status: complete, 2026-12-28; replay of stored answers, exploratory
Question: Which cheap check best tells right local answers from wrong ones?
Answer: Two simple code checks with different blind spots. Together they accepted 0.673 of single answers with no errors. Three agreeing samples accepted 0.453 and were right 0.923 of the time.

## Key numbers
- Retry until both checks pass, up to 3 tries: 0.895 right for about 420 tokens. A plain vote of 15 scored 0.877 for about 4,250.
- Agreement with a weaker model is a worse check than a second sample of the same model: precision -0.086 [-0.155, -0.025] for mistral.
- Five identical answers are still wrong about 5% of the time.
- Stopping a vote of 5 early saves 23.5% of samples and never changed the winner.

## Do not claim
- That code checks are perfect in general. These two together nearly solve the task.
- That one code check beats agreement on precision: the difference was +0.027 on one task set and -0.042 on the other, neither clear.
- That mixing models never helps. The other models here were much weaker.

## Setup
- qwen2.5 7B, `multi_hop` depth 4. 195 tasks with 15 stored samples; 80 tasks with 3. No new calls.

## More detail
- `README.md`; `results-2026-12-28.txt`
