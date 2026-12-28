# 001: Do agents that confer beat one agent?

Topics: peers, sampling
Status: complete, 2026-08-30
Question: At equal token cost, does one round of deliberation beat agents that do not communicate?
Answer: No. Three agents plus one revision round scored 0.61 for 500,045 tokens; five independent samples with a vote scored 0.61 for 269,982. One added sentence of prompt scored 0.72 for 51,898 tokens.

## Key numbers
- Single sample 0.51; vote of 3: 0.58 (p=0.0125); vote of 7: 0.63.
- Prompt 'work through the reporting chain step by step' (called B1n): 0.72.
- Unanimous answers were right 0.78 of the time both before and after deliberation, but unanimity rose from 0.30 to 0.48 of tasks.

## Do not claim
- That deliberation made agents revise. Agents never saw their own first answer, so 'changed its mind' means 'answered again' (see 010).
- That deliberation cannot help: against a fresh redraw it gained +0.072 [+0.019, +0.124] on this bare prompt.

## Setup
- qwen2.5 7B, `multi_hop` depth 4, 195 tasks (seeds 5000-5194), temperature 0.7.

## More detail
- `README.md` for all arms; `run.py` holds the peer prompt that later experiments reuse
