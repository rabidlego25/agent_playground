# 005: Does the mixed panel work with a good prompt?

Topics: peers
Status: complete, 2026-09-01
Question: With the step-by-step prompt, does a three-model vote beat its best member?
Answer: No. The vote scored 0.58 against 0.67 for qwen2.5 alone. The prompt helped qwen2.5 and mistral but not llama3.1.

## Key numbers
- Prompt gain: qwen2.5 +0.154, mistral:7b +0.108, llama3.1 -0.026 (not significant).
- Mixed panel with deliberation: 0.49 for 700,694 tokens.
- qwen2.5 lost 0.123 when it read the two weaker models' answers.

## Do not claim
- That independent errors are enough: the panel had them and still lost, because two members were too weak.
- That a prompt fix transfers between models.
- That llama3.1 was cut off by the token cap: it scored the same on the uncut tasks. A rerun at 1,600 tokens is still owed.

## Setup
- Same 195 tasks and models as 003; B1n prompt; 800-token cap.

## More detail
- `README.md`
