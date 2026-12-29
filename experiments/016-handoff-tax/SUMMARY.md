# 016: What does splitting one chain across agents cost?

Topics: splitting
Status: complete, 2026-12-06
Question: If several agents each do part of one reasoning chain, how much accuracy is lost?
Answer: A lot. One agent scored 0.55; four agents passing exact state scored 0.06. The loss came mostly from miscounting short sub-chains, not from the handoff.

## Key numbers
- Two agents, exact state: 0.44. Two agents, written notes: 0.19. Four agents, written notes: 0.21.
- Output tokens per right answer: one agent 413; best split 636; worst split 7,264.
- Asked for 3 levels up, qwen2.5 went too far in 70 of 100 cases.

## Do not claim
- That notes beat exact state. None of the 21 successes with four note-passing agents was a true relay; one agent usually solved the whole chain.
- That there is one fixed cost per handoff.

## Setup
- qwen2.5, `multi_hop` depth 12, 100 tasks (seeds 5000-5099), temperature 0.

## More detail
- `README.md`; `note_coding.csv`
