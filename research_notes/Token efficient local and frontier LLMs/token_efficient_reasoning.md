# Token-efficient reasoning at inference time (focus: open-weight 1B-14B)

Compiled 2026-12-28. Read-depth tags: [TEXT] = I read the relevant passages of the paper text myself; [PAGE] = full page/PDF fetched but read through a summarising fetch tool (numbers not eyeball-checked; long pages sometimes truncated at 100k chars); [ABS] = abstract only; [SNIP] = search-result snippet only. All accuracy/token figures are from different harnesses and are not comparable across sources. "Tokens" = output (generated) tokens unless said otherwise; almost no source reports input tokens separately.

Training status key: [PROMPT], [DECODE] (sampler/logit/stopping change, no training), [PROBE] (no weight training but needs hidden states or a small fitted vector), [TRAIN].

## Q1. Prompt-level methods (concise CoT, chain of draft, token budgets, no-think, answer-only)

### Takeaway
Prompt-only shortening is modest and safe ("be concise": about 12% fewer tokens, no accuracy change on 1.5-7B models) or large and lossy (chain of draft and hard word budgets lose 8-60 points on some models under 7B). The large CoD savings quoted for frontier models (80% fewer tokens for -4 points) do not transfer to 1.5-3B models.

### Cited Findings
- [PROMPT] Chain of Draft (arXiv:2502.18600, Feb 2025), GSM8K: GPT-4o CoT 95.4% / 205 tok vs CoD 91.1% / 44 tok; Claude 3.5 Sonnet CoT 95.8% / 190 vs CoD 91.4% / 40. [PAGE] — [CoD paper](https://arxiv.org/html/2502.18600v2)
- Same paper, Table 6, small models on GSM8K (Standard / CoT / CoD): Qwen2.5-1.5B 5.7%/7 tok, 32.5%/141, 24.2%/75; Qwen2.5-3B 7.2%/3, 59.1%/236, 43.1%/41; Llama-3.2-3B 3.9%/17, 70.7%/195, 52.5%/98; Zoom-SLM-2.3B 5.9%/4, 77.7%/129, 50.9%/56. So CoD lost 8-27 points on every small model. No fine-tuning; few-shot details for the small-model runs not stated. [PAGE] — [CoD paper](https://arxiv.org/html/2502.18600v2)
- [PROMPT] Zero-shot concise prompts on GSM8K, five models 1.5-7B (Findings of ACL 2025, arXiv:2502.20122), baseline -> prompt, accuracy%/tokens. [TEXT, Table 1] — [ACL paper](https://aclanthology.org/2025.findings-acl.1289.pdf)

| Model | Default | "Be concise" | "limit to 100 words" |
|---|---|---|---|
| Llama-3.2-3B | 77.3 / 220 | 78.2 / 168 | 71.7 / 130 |
| Gemma-2-2B | 65.4 / 200 | 64.2 / 163 | 56.5 / 130 |
| Qwen2.5-3B | 84.4 / 301 | 83.8 / 258 | 63.8 / 69 |
| Qwen2.5-Math-1.5B | 82.8 / 306 | 82.9 / 304 | 81.7 / 298 |
| DeepSeekMath-7B | 80.4 / 182 | 80.7 / 181 | 77.4 / 173 |

- Same paper: the "use less than N tokens" prompt with model-estimated N averaged 79.8% relative accuracy and 121% relative length (i.e. worse on both); on Qwen2.5-3B it collapsed to 22.2% / 30 tok. The most aggressive hand-written prompt averaged 61% relative accuracy at 49% length. Math-tuned 1.5B/7B models largely ignored length prompts. [TEXT] — [ACL paper](https://aclanthology.org/2025.findings-acl.1289.pdf)
- [PROMPT] Token-budget-in-prompt TALE-EP (arXiv:2412.18547, Dec 2024): GPT-4o-mini over 7 datasets 461 tok/83.75% -> 149 tok/81.03%. Budgets set too low are ignored ("token elasticity": a 10-token budget gave 157 tokens, a 50-token budget 86). On Llama-3.1-8B with GSM8K, TALE-EP gave 71.8% / 112 tok vs vanilla CoT 77.6% / 242 tok (accuracy loss of about 6 points). The paper's better 8B results need training (TALE-SFT 78.6% / 140 tok). [PAGE] — [TALE](https://arxiv.org/html/2412.18547)
- [PROMPT] On Phi-4-reasoning (14B), brevity prompts cut output about 63% but accuracy still fell and it still used about 5.9x the tokens of non-reasoning Phi-4 (arXiv:2507.04023, Jul 2025). [PAGE, truncated; per-prompt accuracy is in an unread appendix] — [paper](https://arxiv.org/html/2507.04023)
- [PROMPT/template] "NoThinking" = prefill an empty/dummy think block ("Okay, I think I have finished thinking.") (arXiv:2504.09858, Apr 2025). Main model is DeepSeek-R1-Distill-Qwen-32B: 3.3-3.7x fewer tokens and parity on MiniF2F/ProofNet; lags at pass@1 on AIME/AMC, but wins at matched low budgets (AMC23 at 700 tok: 51.3 vs 28.9). R1-distill 7B and 14B "exhibit similar behavior" (appendix, figures only). [TEXT] — [NoThinking](https://arxiv.org/pdf/2504.09858)
- [PROMPT] A concise prompt on Qwen3-32B thinking: -25% thinking tokens, -2.7 accuracy points over 528 hard problems; on EXAONE-4.0-32B / Granite-4.2-30B only -8% / -14% tokens (arXiv:2610.18862, Oct 2026). [PAGE] — [DoubtLess](https://arxiv.org/html/2610.18862v1)
- Grading caveat (arXiv:2612.09347, Dec 2026): for untouched SmolLM3-3B with a concise prompt, a strict grader wrongly rejected 24.5% of answers (51% of multiple choice); accuracy read 0.592 strict vs 0.833 corrected. Phi-4-mini-reasoning with a concise prompt still used 762 tok/question (0.799); Qwen3.5-2B 354 tok (0.804); SmolLM3 209 tok. [PAGE, truncated] — [paper](https://arxiv.org/html/2612.09347)

### Inferences
- Tokens per correct answer (computed from CoD Table 6): CoD is still cheaper per correct answer (Qwen2.5-3B 96 vs 400; Qwen2.5-1.5B 310 vs 435; Llama-3.2-3B 187 vs 276), but the accuracy drop disqualifies it when a fixed accuracy is required.
- "Be concise" is the only prompt here with no measured accuracy cost on small instruct models; expected saving is small (0-24% per model).
- Any local test of length prompts should check the answer parser on short outputs, since format changes can look like accuracy changes.

### Gaps
- I found no independent replication of CoD specifically on 7-14B models, and no frontier-vs-small replication study.
- "Answer-only for easy items": no prompt-only study found with a measured easy/hard split on small models. The only data point: Direct Answer via *fine-tuning* on external data fell to 25% relative accuracy at 1.4% length ([ACL paper](https://aclanthology.org/2025.findings-acl.1289.pdf)), and CoD Table 6 "Standard" (answer-only) scores 4-7% on GSM8K for 1.5-3B models.

## Q2. Decoding-time methods without training

### Takeaway
The safe training-free savings are about 15-30% of thinking tokens, using signals at reasoning boundaries (end-of-think probability, internal confidence). Stopping because the running answer repeats is contradicted by a late-2026 preregistered study, and forcing longer thinking ("Wait") mostly wastes tokens.

### Cited Findings
- [DECODE] ThinkBrake (arXiv:2510.00546, v5 Apr 2026): at each sentence boundary inject </think> when log p(top other token) - log p(</think>) <= tau. Average over math/science sets, accuracy before -> after, thinking-token reduction: Qwen3-4B 77.3->77.4, -18.7%; Qwen3-4B-Thinking 83.7->79.7, -26.5%; Qwen3-14B 81.7->82.0, -15.8%; DeepSeek-R1-7B 64.9->63.2, -30.0%; Phi-4-Reasoning 72.8->72.7, -13.5%. Hindsight oracle: +8% accuracy at -72% tokens. tau is model-specific (0.1 vs 2.5). [PAGE, truncated] — [ThinkBrake](https://arxiv.org/html/2510.00546v5)
- [DECODE] Self-consensus early exit is unsafe (arXiv:2609.09989, 9 Sep 2026), R1-Distill-Qwen-7B and Qwen3-8B development, larger unseen models for test: the first 3-probe consensus fires on 1,477/1,500 trajectories and is right 50.5% of the time vs 90.7% run to completion. 0 of 3,520 consensus rules passed preregistered gates (e.g. <=1.0 pp drop with >=10% saving); saving 10% cost 2.66 pp, 20% cost 6.17 pp, 30% cost 11.8 pp. The same paper reproduced CertaIndex (CoT) at its default: -56 to -70 pp while saving 77-90% of tokens. [TEXT] — [paper](https://arxiv.org/pdf/2609.09989)
- [DECODE] Same study's control, DEER (confidence read at reasoning boundaries, no training): -0.33 pp at 28.2% tokens saved (conservative), -1.03 pp at 29.6% (balanced), -2.75 pp at 31.9%. [TEXT] — [paper](https://arxiv.org/pdf/2609.09989)
- Contradicting earlier positive claims for answer-consistency: "Answer Convergence as a Signal" (arXiv:2506.02536, Jun 2025, rev. Sep 2025) reports >40% token reduction on NaturalQuestions with improved accuracy, five open models, math models settling after about 60% of steps (its third method is supervised). [ABS] — [paper](https://arxiv.org/abs/2506.02536)
- [DECODE] DoubtLess (arXiv:2610.18862, Oct 2026): a small copy (Qwen3-0.6B) prompted brief vs verbose supplies a logit offset to Qwen3-32B: -31% thinking tokens, 72.2%->72.2% AIME25, 81.1->83.3 AIME24; latency -24%. Tested only with 30-32B targets; needs two models in memory. [PAGE] — [DoubtLess](https://arxiv.org/html/2610.18862v1)
- Budget forcing to *extend* (s1, arXiv:2501.19393) re-tested (arXiv:2612.02436, 1 Dec 2026, about 410k answers, ten models): four "Waits" on s1-32B +0.67 pp (95% CI -0.67..+2.00) for +28% thinking tokens; capping at 2,000 tokens costs 10.8 pp; identical greedy requests change 3-7% of grades. R1-Distill-Qwen-7B at a 16,384 budget: 0->4 Waits gives 84.2->81.5% (CI of change -5.8..+0.4), thinking 4,594->13,563 tokens, traces hitting cap 9%->60%. A stop-forcing-at-first-loop rule (exploratory) recovered +3.8 pp with 32% fewer tokens. [TEXT for loop result, ABS for headline] — [paper](https://arxiv.org/abs/2612.02436)
- 1.5B corroboration (GitHub repo, unreviewed, undated; R1-Distill-1.5B, MATH500 n=200): Waits 0..3 give 74.5/73.0/72.0/71.5% at 3,126/4,419/5,736/6,858 tok. Truncating: 1,024-budget 63.0% (985 tok), 2,048 70.5% (1,635), 4,096 73.5% (2,466), uncut 74.5% (3,126). A frequency penalty of 0.3 with extensions cut accuracy to 65.0%. [PAGE] — [repo](https://github.com/bukhari-hamzamukhtar/budget-forcing-small-models)
- Hard token caps on reasoning models: Phi-4-reasoning 72.2%->53.5% at a 1,024 cap; -plus 69.5->44.3%; Qwen3 collapses below about 512 tokens (arXiv:2507.04023). [PAGE] — [paper](https://arxiv.org/html/2507.04023)
- [PROBE] NEAT (Findings of ACL 2026): neuron-activation-based stopping, 22-28% token reduction over four benchmarks. [SNIP] — [paper](https://aclanthology.org/2026.findings-acl.1231.pdf)
- [PROBE] SABER (arXiv:2608.27963, Aug 2026): adversarial-branch stability probing, -30 to -40% reasoning tokens at comparable accuracy. [SNIP] — [paper](https://arxiv.org/pdf/2608.27963)
- [PROBE] "Reasoning Theater" (arXiv:2603.05488): exiting at 95% probe confidence on MMLU keeps 97% of performance with 68% fewer generated tokens (probe must be fitted). [SNIP] — [paper](https://www.alphaxiv.org/abs/2603.05488)

### Inferences
- For an ollama user: hard caps (num_predict) and empty-think prefill are available through the API/template; boundary-logit methods (ThinkBrake, DEER) need token-level log-probabilities and mid-stream intervention, which likely requires a custom loop (unverified for current ollama).
- A cap is not early exit: truncation losses are large and predictable, so set caps well above the typical natural length.
- Probe tokens must be counted; the unsafe-consensus paper shows a 4-7 pp gap between gross and net savings.

### Gaps
- No measured study found of repetition-penalty effects on ordinary (non-extended) CoT token efficiency for small models.
- ThinkBrake/DEER results below 4B: none found.

## Q3. Reasoning models vs instruct models, and overthinking

### Takeaway
On math-heavy tasks small thinking models are much more accurate but cost 5-14x the tokens; the premium is worth it on hard items and wasted on easy ones. Which wins per correct answer depends on the difficulty mix, so routing beats picking one mode.

### Cited Findings
- 14-task average, same harness (arXiv:2507.04023, Jul 2025): accuracy / avg output tokens. Qwen2.5-7B-I 61.4 / 287 vs Qwen3-8B 82.1 / 3,028; Qwen2.5-14B-I 63.7 / 260 vs Qwen3-14B 86.5 / 3,608; Qwen2.5-3B-I 45.8 / 331 vs Qwen3-4B 81.9 / 3,091; Phi-4 (14B) 78.9 / 379 vs Phi-4-reasoning 72.2 / 6,066 (reasoning worse AND 16x longer); Llama-3.1-8B 48.8 / 366; Mistral-7B 27.7 / 207. [PAGE] — [paper](https://arxiv.org/html/2507.04023)
- Qwen3 thinking off vs on, same weights (arXiv:2612.35187, 21 Dec 2026): GSM8K 1.7B 83.0% / 320 tok vs 90.7% / 2,269; 0.6B 59.0% / 254 vs 79.0% / 1,783. MATH-500 L1-4: 1.7B 77.5% / 634 vs 89.7% / 3,955; 0.6B 58.7% / 502 vs 78.4% / 4,023. [PAGE] — [SAND](https://arxiv.org/html/2612.35187v1)
- [PROBE] SAND routing in the same paper: decode two thinking-off drafts (one plain, one with a "thinking" steering vector fitted on 34 questions); run thinking only if they disagree. GSM8K Qwen3-1.7B: 89.7% at 1,336 tok, thinking invoked on 19.7% (vs 90.7% at 2,269 always-think). Qwen3-0.6B: 78.0% at 1,609 tok, thinking on 47% (little saving). [PAGE] — [SAND](https://arxiv.org/html/2612.35187v1)
- "The Price of a Second Thought" (arXiv:2505.22017): most thinking models are less token-efficient than their instruct counterparts; they waste compute on easy problems and add value on hard ones such as AIME24. Experiments are 32B scale. Instruct-drafts-outline then thinker (CoThink): -21.1% tokens, +1.66% accuracy. [PAGE] — [paper](https://arxiv.org/html/2505.22017)
- Qwen3-0.6B on GSM8K: longer thinking budgets 53.5%->48.5%; eight non-thinking samples voting 62.5% at about 2,114 tok/problem. Non-peer-reviewed book chapter; its 53.5% conflicts with the SAND paper's 59.0/79.0 (different harness). [SNIP] — [programmer.ie](https://programmer.ie/books/inference/33-chapter/)
- Domyn-Small 10B reports about one third the tokens of Qwen3.5-9B on core reasoning benchmarks (vendor report, a trained-model property). [SNIP] — [arXiv:2607.20448](https://arxiv.org/html/2607.20448)

### Inferences
- Computed tokens per correct answer (2507.04023): Qwen2.5-7B about 470 vs Qwen3-8B about 3,700; Phi-4 about 480 vs Phi-4-reasoning about 8,400. Instruct wins per correct answer, but cannot reach the thinking models' accuracy, so it is not a like-for-like substitute.
- For the stated goal (same accuracy, fewer tokens) the practical lever is per-item routing between thinking-off and thinking-on of one model.

### Gaps
- No clean Qwen3-4B/8B (or Qwen3.5) thinking on/off table with token counts from a single source was found, beyond budget-capped numbers.
- Nothing on qwen2.5-class instruct models' overthinking on easy items.

## Q4. Many short samples + vote/verify vs one long chain

### Takeaway
With thinking on, one uninterrupted chain beats splitting the budget; with thinking off, a few medium-length votes (about 4) can help. Stop-when-decided sampling rules cut samples 4-7x against N=40 on GSM8K at no loss, but savings shrink a lot when the model is weak on the task.

### Cited Findings
- Fixed 8,000-token budget, 215 MATH-500 problems, majority vote (personal project write-up, 10 Oct 2026; unreviewed). [PAGE] — [write-up](https://bhuwanadhikari.com.np/projects/2026-10-10-think-longer-or-think-wider/)

| Split | 1.7B think | 4B think | 1.7B no-think | 4B no-think |
|---|---|---|---|---|
| 1x8000 | 90.3 | 94.7 | 77.5 | 87.5 |
| 2x4000 | 85.6 | 90.4 | 77.6 | 87.4 |
| 4x2000 | 80.1 | 84.5 | 79.9 | 88.7 |
| 8x1000 | 72.5 | 72.3 | 77.8 | 85.9 |
| 16x500 | 51.2 | 53.3 | 64.0 | 70.0 |

  (Qwen3; the 4x2K gain was significant for 1.7B, not for 4B. A single thinking chain used about 3,900 tok, under half its cap.)
- Adaptive stopping benchmark, accuracy and mean samples, fixed N=40 vs rules (GitHub, undated; grader-free answer grouping, no CIs yet). [PAGE] — [repo](https://github.com/EllenSyuu/self-consistency-stopping)

| Setting | 1 sample | N=40 | Adaptive-Consistency | ESC | ConSol |
|---|---|---|---|---|---|
| GSM8K Llama-3-8B-I | 76.8 | 87.0 | 86.9 @10.1 | 86.9 @15.2 | 87.0 @6.2 |
| MATH Llama-3.1-8B-I | 33.1 | 52.9 | 52.9 @26.8 | 54.4 @54.2 | 55.3 @44.5 |
| MATH Gemma-2B | 9.3 | 22.8 | 22.8 @36.3 | 23.8 @63.5 | 24.5 @81.4 |

  (Some rules exceed 40 samples. Token counts given only for QwQ-32B AIME25: N=40 643K tok/question, Adaptive-Consistency 260K, ConSol 171K, ESC 707K.)
- Same-budget agent workflows vs self-consistency, Qwen2.5-3B (4-bit, local) plus Qwen3 and Phi-4-mini checks (arXiv:2612.15580, 25 Nov 2026): no coordination workflow detectably beat the best SC or single call at equal or lower total tokens on any of five tasks; debate used 3.1x the tokens of the cheapest SC at least as accurate; a generated token cost 29-39x the GPU energy of a prompt token. [ABS] — [paper](https://arxiv.org/abs/2612.15580)
- Shared fixed window: self-consistency matched or beat debate in 93% of 980 settings, five open models, four tasks (arXiv:2610.23246, 16 Oct 2026). [ABS] — [paper](https://arxiv.org/abs/2610.23246)
- Majority voting on GPQA-Diamond (arXiv:2608.11403, 11 Aug 2026), up to N=64: Qwen2.5-7B 0.342->0.369, Llama-3-8B 0.273->0.313 pooled, while per-problem accuracy fell on 56.6% / 65.7% of problems. No token counts. [PAGE] — [paper](https://arxiv.org/html/2608.11403v1)
- [DECODE] CASE, confidence filtering plus difficulty-adaptive stopping (Findings of EMNLP 2026) [SNIP] — [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.1983/); DA-ESC for small models, sets the voting window from first-token probabilities (SSRN, Aug 2026), "substantially" fewer tokens, figures not seen [SNIP] — [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7225570); CoT+PoT two-sample agreement claims 5.4x / 3.8x token efficiency over ASC / ESC (arXiv:2604.17433) [SNIP] — [paper](https://arxiv.org/pdf/2604.17433)
- Verification/best-of-N with NoThinking: with a perfect verifier, parallel NoThinking beats Thinking with 7x lower latency and 4x fewer total tokens; without a verifier, confidence-based selection was often much worse than majority voting (e.g. AIME24 NoThinking 3500: majority 46.7 vs confidence-highest 20.0). DeepSeek-R1-Distill-Qwen-32B. [TEXT] — [NoThinking](https://arxiv.org/pdf/2504.09858)

### Inferences
- A lossless rule needing no calibration: stop sampling once the leading answer cannot be overtaken by the remaining draws (e.g. 3 identical answers out of a planned 5). It returns the same answer as full N by construction; savings depend on agreement rate.
- At N around 5 (where extra samples stop mattering), adaptive rules can save at most roughly 40% of sampling; the 4-7x headline ratios are relative to N=40.
- Voting helps when per-item accuracy is above the plurality threshold and concentrates errors otherwise; it cannot be assumed to help on hard items.

### Gaps
- No peer-reviewed head-to-head of one long chain vs k short chains at matched tokens on qwen2.5/llama-class instruct models.
- Token-level (not sample-count) savings for adaptive SC on models under 14B not found.

## Q5. Claims that failed to replicate or reverse on small models

### Takeaway
The main reversals: CoD on sub-3B models, answer-repetition early exit, "Wait" budget extension, model-estimated token budgets, and majority voting on hard items.

### Cited Findings
- CoD: parity-like results on frontier models, -8 to -27 pp on 1.5-3B (arXiv:2502.18600, same authors). [PAGE] — [CoD](https://arxiv.org/html/2502.18600v2)
- Estimated-budget prompting: 22.2% on Qwen2.5-3B vs 84.4% default. [TEXT] — [ACL paper](https://aclanthology.org/2025.findings-acl.1289.pdf)
- Self-consensus early exit: -40 pp on first consensus. [TEXT] — [2609.09989](https://arxiv.org/pdf/2609.09989)
- s1 "Wait" scaling: effect near zero on s1-32B; the author's pipeline did not reproduce the published s1-32B baseline, so the setups differ. Across six reasoning models the effect at 8,192 tokens was small and positive, driven by two (R1-Distill-Llama-8B +4.17, QwQ-32B +2.95). [TEXT/ABS] — [2612.02436](https://arxiv.org/abs/2612.02436)
- CoT degrades faster than direct answers when the output vocabulary is restricted at decode time, 21 checkpoints (arXiv:2612.03969, 2 Dec 2026); relevant if pruned-vocabulary models are used. [ABS] — [paper](https://arxiv.org/abs/2612.03969)
- Reported compression gains can be grader artifacts: a +50.1 pp SmolLM3 science "gain" became +2.6 pp under a corrected grader; sharing decode seeds across requests made cost ratios swing 0.66-0.94. [PAGE] — [2612.09347](https://arxiv.org/html/2612.09347)

### Inferences
- Frontier-model token savings should be treated as hypotheses on 1-14B models until re-measured with paired seeds and a validated parser.

### Gaps
- Single-author or unreviewed status applies to 2612.02436, the GitHub repos and blog write-ups; I found no second replication of the unsafe-consensus result.

## Q6. What the second half of 2026 added

### Takeaway
Late-2026 work is mostly corrective (consensus exit unsafe, Wait-forcing null, grading pitfalls, agent workflows not beating plain sampling), plus two new inference-time savers: contrastive small-model steering and draft-disagreement routing into thinking.

### Cited Findings
- Aug 2026: voting backfire on hard items for 7-8B — [2608.11403](https://arxiv.org/html/2608.11403v1) [PAGE]
- Sep 2026: self-consensus unsafe, boundary confidence works — [2609.09989](https://arxiv.org/pdf/2609.09989) [TEXT]
- Sep 2026: [TRAIN] TokenProbe, RL compression guided by token log-probs, claims -76% tokens — [2609.33970](https://arxiv.org/abs/2609.33970) [ABS]
- Oct 2026: DoubtLess [DECODE] — [2610.18862](https://arxiv.org/html/2610.18862v1) [PAGE]; shared-window SC vs debate — [2610.23246](https://arxiv.org/abs/2610.23246) [ABS]
- Nov-Dec 2026: equal-budget workflows vs SC — [2612.15580](https://arxiv.org/abs/2612.15580) [ABS]; budget forcing null — [2612.02436](https://arxiv.org/abs/2612.02436); compression evaluation pitfalls — [2612.09347](https://arxiv.org/html/2612.09347); SAND routing — [2612.35187](https://arxiv.org/html/2612.35187v1) [PAGE]

### Inferences
- Summary by training requirement. Off-the-shelf, prompt/template only: "be concise", empty-think prefill / no-think, generous token cap, stop-when-decided voting. Off-the-shelf, custom decoding loop: ThinkBrake, DEER, DoubtLess, loop detection. Needs fitted probe/vector: NEAT, Reasoning Theater, SAND. Needs training: TALE-PT, self-training BoN (30% shorter at held accuracy, [ACL paper](https://aclanthology.org/2025.findings-acl.1289.pdf)), budget-forcing RL, TokenProbe.
- Trained comparison point: budget-forcing RL on edge models reports 72% vs 34% at a 1,000-token budget ([arXiv:2603.16867](https://smallaimodel.substack.com/p/2026-03-18-efficient-reasoning-on), [SNIP], via a secondary newsletter).

### Gaps
- Coverage of H2 2026 is not exhaustive: search-driven, about two dozen pages; several items are abstract or snippet only.
