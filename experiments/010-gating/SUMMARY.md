# 010: When should an agent listen to its peers?

Topics: peers
Status: complete; corrected 2026-11-29 and 2026-12-28
Question: Can an agent use peer disagreement to decide when to revise?
Answer: Not established. Acting only when every peer disagrees gained +0.074, but answering again without reading them gained +0.079. Peers help detect a likely error; reading their answers added nothing measurable.

## Key numbers
- Already-wrong agents: +0.492 after peers, +0.450 by a fresh redraw.
- Already-right agents: -0.267 after peers, -0.291 by a fresh redraw.
- Agreement predicts right peers: AUC 0.894. When all peers agree with the agent it is wrong 0.148 of the time.

## Do not claim
- -0.040, +0.101, 0.934 or 0.032. Those are the original numbers from a scoring bug.
- That deliberation helps when wrong and hurts when right. That pattern is regression to the mean.

## Setup
- Zero new calls: 1,170 stored cases from 001 and 004.

## More detail
- `README.md`: read the two correction boxes only; the text under them is superseded
- `redraw-null-2026-12-28.txt`
