# 017: Does a swarm forget a bad start?

Topics: peers
Status: part a complete, 2026-12-28; part b (the swarm) pending
Question: Does showing agents their own answer make them follow each other more, and does a swarm then stay stuck on a wrong start?
Answer: Part a only. Seeing its own answer did not clearly make an agent follow the group more (+0.041 [-0.069, +0.151]). Agents do cling to text labelled as their own (+0.150 [+0.056, +0.243]). Whether a swarm gets stuck is not known yet.

## Key numbers
- With two right peers, an agent recovered from a wrong answer 0.433 of the time when it was labelled its own, 0.639 when labelled a peer's.
- Forecast for the swarm, frozen before it ran: gap after 4 rounds 0.114 (own answers hidden), 0.180 (shown).

## Do not claim
- That swarms recover from, or lock in, a bad start. The forecast is not a finding.
- That showing agents their own answer has no effect on coupling. Up to about +0.15 is not ruled out.

## Setup
- 017a: 97 tasks, 2,231 single calls. 017b: 8 agents, 4 rounds, 20 tasks, 2,560 calls. qwen2.5.

## More detail
- `README.md` for hypotheses and decision rules
