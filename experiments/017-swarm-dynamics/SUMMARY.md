# 017: Does a swarm forget a bad start?

Topics: peers
Status: complete, 2026-12-29
Question: Does showing agents their own answer make them follow each other more, and does a swarm then stay stuck on a wrong start?
Answer: Only partly. After 4 rounds, swarms that started right were still 0.33 more accurate than swarms that started wrong. The forecast from single calls was 0.11. Seeing its own answer made no clear difference to that, though agents do cling to text labelled as their own.

## Key numbers
- With two right peers, an agent recovered from a wrong answer 0.433 of the time when it was labelled its own, 0.639 when labelled a peer's.
- The label itself: +0.150 [+0.056, +0.243]. Effect of showing own answers on following peers: +0.041 [-0.069, +0.151].
- Gap after 4 rounds: 0.331 [0.169, 0.500] with own answers hidden, 0.338 [0.150, 0.506] shown. Forecasts were 0.114 and 0.180.
- Of 40 swarms that started all wrong, 8 ended with nobody right and 5 with everybody right.

## Do not claim
- That swarms lock in for good. Only 4 rounds were run, and the interval is wide.
- That single-call results predict a swarm. The first round was predicted well, later rounds were not.
- A reason for the miss. Peers seem to pull harder in later rounds, but that was found afterwards.
- That showing agents their own answer has no effect on coupling. Up to about +0.15 is not ruled out.

## Setup
- 017a: 97 tasks, 2,231 single calls. 017b: 8 agents, 4 rounds, 20 tasks, 2,560 calls. qwen2.5.

## More detail
- `README.md` for hypotheses and decision rules
