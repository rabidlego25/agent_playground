# 003: Does mixing model families fix deliberation?

Topics: peers
Status: complete, 2026-08-30; main question not testable
Question: Does a panel of three different models lose less from deliberation than three copies of one model?
Answer: Not testable: the members were too unequal. A vote of the three (0.43) was worse than qwen2.5 alone (0.51, p=0.007).

## Key numbers
- Solo: qwen2.5 0.51, llama3.1 0.22, mistral:7b 0.18.
- After reading peers: qwen2.5 0.50, llama3.1 0.19, mistral 0.31 (+0.13).
- Panel with deliberation 0.50, equal to qwen2.5 alone at 9.5 times the tokens.

## Do not claim
- That model size predicts ability: llama3.1 8B is the largest and was second weakest.
- Anything from the 'changed answer' rates. Agents never saw their own first answer, so 'changed its mind' means 'answered again' (see 010).

## Setup
- qwen2.5, llama3.1, mistral:7b; same 195 tasks as 001; bare prompt.

## More detail
- `README.md`
- 005 repeats this with a better prompt
