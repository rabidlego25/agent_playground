# 012: What does a longer context cost?

Topics: runtime
Status: complete, 2026-09-21; largest cell not run
Question: What do a bigger context window and a longer prompt cost in speed and accuracy?
Answer: Reserving a 32k window costs memory only. Filling it is slow: about 190 s to read 29,900 tokens. Accuracy did not drop.

## Key numbers
- Prompt reading: 0.49 s at 155 tokens, 19 s at 4,418, 65 s at 12,911, 190 s at 29,900.
- Memory: 6.4 GB at a 32k window, 5.3 GB at 4k.
- Accuracy 0.55 at 155 tokens, 0.85 at 12,911 (p=0.070), 0.80 at 29,900.

## Do not claim
- That longer prompts improve accuracy: n=20 and not significant.
- The cell names as token counts: real prompts were 2.13 times longer than the labels.

## Setup
- qwen2.5, `multi_hop` depth 3, 20 tasks, temperature 0, M1 Pro 16 GB, ollama 0.30.10.

## More detail
- `README.md`
