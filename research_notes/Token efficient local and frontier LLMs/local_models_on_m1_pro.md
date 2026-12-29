# Local LLMs on a 16 GB Apple M1 Pro: models, runtimes, quantisation, serving (researched 2026-12-28)

Access tags: **[page]** = page fetched 2026-12-28 (the fetch tool returns a model-made extraction, so exact figures should be re-checked before being quoted as load-bearing; long pages may be partial). **[snippet]** = search-result summary only. **[pdf]** = text read directly from the PDF (the energy appendix only). **[local-note]** = taken from the existing notes in `../llm-efficiency/notes/` (dated 2026-11-29), which cite the URL given; not re-fetched. **[local-meas]** = measured on the target machine. **VENDOR** = vendor's own claim.

## Q1. Strongest open-weight models that fit in about 10-11 GB

### Takeaway
On available evidence, Qwen3.5-9B (Apache-2.0) is the best-documented all-round small model that fits comfortably, with Gemma 4 12B QAT (Apache-2.0, 6.7 GB) the stronger alternative on coding by vendor numbers. No independent leaderboard dated December 2026 covers these on instruction following, tools, reasoning and code together.

### Cited Findings
- Qwen3.5-9B: Apache-2.0; card citation says February 2026 (another source gives 2026-03-02). VENDOR scores: IFEval 91.5, BFCL-V4 66.1, TAU2 79.1, GPQA-D 81.7, MMLU-Pro 82.5, LiveCodeBench v6 65.6; Qwen3.5-4B: 89.8, 50.3, 79.9, 76.2, 79.1, 55.8; gpt-oss-20b: IFEval 88.2, GPQA-D 71.5, MMLU-Pro 74.8, LCB 74.6 — [Qwen3.5-9B card](https://huggingface.co/Qwen/Qwen3.5-9B) [page]
- Qwen3.5-9B file sizes: Q8_0 9.53 GB, Q6_K 7.46 GB, Q4_K_M 5.68 GB — [Unsloth GGUF repo](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/tree/main) (2026-11-29) [local-note]
- Gemma 4 12B-it: Apache-2.0; technical report arXiv 2607.02770 dated 2026-07-02 (announced 2026-06-03 per [Ziraph](https://ziraph.com/blog/apples-to-apples-mlx-vs-llama-cpp-gemma-4)). VENDOR: MMLU-Pro 77.2, GPQA-D 78.8, AIME 2026 77.5, LiveCodeBench v6 72.0, Tau2 69.0; native function calling (no separate benchmark seen) — [model card](https://huggingface.co/google/gemma-4-12B-it) [page]
- Gemma 4 12B QAT Q4_0 GGUF is 6.72 GB — [Unsloth Gemma 4 QAT](https://unsloth.ai/docs/models/gemma-4/qat) (2026) [local-note]
- gpt-oss-20b (Aug 2025, MoE 3.6B active) native MXFP4 file is 12.1 GB, i.e. above the 10-11 GB budget — [llama.cpp guide #15396](https://github.com/ggml-org/llama.cpp/discussions/15396) [local-note]. Measured on this machine: out of GPU memory at depth 8192 with all experts on GPU; runs with experts partly on CPU (`-ncmoe 6`: decode 37.7 tok/s at depth 0, 31.5 at 8192) — `../llm-efficiency/README.md` (2026-11-30) [local-meas]
- Independent small tool-calling bench (undated 2026; **Mac mini M4 16 GB**, not M1 Pro; n=50 per BFCL category). BFCL average of simple/multiple/parallel: Bonsai-8B 1-bit 73.3; Gemma 4 E4B 65.3; Qwen3.5-9B 61.3-64.0 across Ollama/llama.cpp/mlx-vlm; Qwen2.5-7B 63.3; Gemma 4 E2B 62.0; Gemma 3 12B 62.0; Llama 3.1 8B 51.3; Mistral-Nemo 12B 49.3. NexusRaven (n=48): Qwen3.5-9B 70.8-77.1, Qwen2.5-7B 70.8, Gemma 4 E4B 60.4, Bonsai-8B 43.8. Time per BFCL query: E2B 1.3 s, Qwen2.5-7B 2.9 s, Qwen3.5-9B 5.4-11.6 s — [small-llm-tool-use-bench](https://huggingface.co/Manojb/small-llm-tool-use-bench) [page]
- Other small releases in Oct-Dec 2026 (aggregator listing; licence and size per that page): Nemotron-Labs Dory2.0 4B (2026-12-22, OpenMDW-1.1); SenseNova Decision 4B (12-23, Apache-2.0); llm-jp-4.2-8b-thinking (12-25, Apache-2.0); Mellum2.1 Instruct 12B with 2.5B active (11-25, Apache-2.0, JetBrains code model); Ternary Bonsai 2.5 27B (11-24, Apache-2.0); Muse Glimmer 1.5 30B dense (12-18, Apache-2.0); Nemotron-Labs Cascade-3 30B with 3B active (12-18, OpenMDW-1.1) — [siloadout](https://siloadout.com/releases/open-weights/) [page]; secondary source, check cards
- Nanbeige4.3-3B (2026-12-08), a 3B agent model, Apache-2.0 — search summary of [BeevR December list](https://beevr.ai/blog/open-source-ai-models-december-2026) [snippet]
- Qwen4-35B-A3B (card cites December 2026; aggregators say 12-03/04), Apache-2.0: "35B with 3B activated, plus 20B n-gram embedding and 2B MTP", 57B params in safetensors. VENDOR: GPQA-D 86.9 — [model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) [page]
- Mistral 5 Nano (preview 2026-12-17) is about 95B total / 6.7B active, under a modified-MIT "Mistral 5 Ecosystem" licence; it cannot fit on 16 GB — [ghacks](https://www.ghacks.net/2026/12/19/mistral-5-nano-and-flash-open-weight/) (2026-12-19) [snippet]
- Larger-than-budget option: Qwen3.6-35B-A3B (2026-04-16) UD-IQ3_XXS 13.2 GB decodes at 22.4 tok/s at depth 0 and 13.4 at 8192 (`-ncmoe 20`), prefill 60 tok/s; background apps cost 34-60% of decode; the mmap'd file was re-read 18-25x per run — `llm-efficiency/README.md` (2026-11-30) [local-meas]
- Retired-generation comparison: on this machine's multi-hop task, qwen2.5 7B scores 0.51, llama3.1 8B 0.22, mistral 7B 0.18 (n=195) — `CLAUDE.md` (2026-08-30) [local-meas]

### Inferences
- By role: (a) structured output and (b) tool calling: Qwen3.5-9B, with a schema constraint; (b, latency-sensitive) Gemma 4 E2B/E4B or Qwen3.5-4B; (c) short reasoning: Qwen3.5-9B or Gemma 4 12B (their vendor GPQA/LCB numbers come from different tables and are not strictly comparable); (d) coding: Gemma 4 12B (LCB 72.0 vs 65.6, both VENDOR), with Mellum2.1 and gpt-oss-20b worth testing.
- Qwen4-35B-A3B is a worse fit than Qwen3.6-35B-A3B: 57B stored parameters at 3 bits is about 21 GB (arithmetic, not a measured file size). The n-gram embedding may be pageable lookups, so it could still run via mmap; untested.
- The 4B vs 9B vendor gap is large on BFCL-V4 (50.3 vs 66.1) and small on TAU2.

### Gaps
- No Qwen 4 model under 30B and no Gemma 5 found. Searches were not exhaustive.
- No independent IFEval or JSON-schema compliance comparison for these exact models on any Mac.
- No GGUF size or benchmark retrieved for Dory2.0, Mellum2.1, Nanbeige4.3 or Qwen4-35B-A3B.
- BFCL official leaderboard not fetched.
- The "1-bit 8B beats 4-bit 9B at tool calls" result rests on n=150 and reverses on NexusRaven; not reliable.

## Q2. ollama vs llama.cpp vs MLX on M1-generation chips

### Takeaway
On M1-class chips decode is bandwidth-bound and the runtimes are close (tied to about 15% in MLX's favour in 2026 tests); llama.cpp tends to read prompts somewhat faster and can run models partly pageable (mmap, expert offload), which MLX cannot. Published 3-4x prefill speedups are M5-only.

### Cited Findings
- Target machine, ollama, qwen2.5 7B Q4: ~26 tok/s decode; prefill ~315 / 231 / 158 tok/s at 155 / 4,400 / 29,900 tokens; 5.3 GB at 4k window, 6.4 GB at 32k — `agent_research/CLAUDE.md` and task brief (2026) [local-meas]
- Target machine, llama.cpp 1.1.0, n=3, clean: decode/prefill(pp4096) at depth 0: Qwen3.5-9B Q4_K_M 21.0 / 234 tok/s; Q8_0 18.3 / 269; Gemma 4 12B QAT 21.7 / 152 (decode 19.2 and prefill ~92 at depth 8192) — `llm-efficiency/README.md` (2026-11-30) [local-meas]
- ollama 0.30.10 to 0.40.19 on this machine: qwen2.5 speed unchanged (25.4 vs 25.5 tok/s), but temperature-0 outputs changed because the default repeat_penalty 1.1 was dropped (cost 0.156 accuracy at temperature 0.7) — `agent_research/CLAUDE.md` (2026-12-04) [local-meas]
- **Base M1 Air (8-core GPU), 16 GB, not M1 Pro**: Gemma 4 12B ~4.9 bpw, 3 runs: long-generation decode llama.cpp (b9330) 7.20 vs MLX 7.16 tok/s; both at 93-97% of the 61 GB/s bandwidth ceiling; MLX startup ~9 s vs ~3 s. The stock mlx-community 4-bit build emitted garbage tokens until re-converted — [Ziraph](https://ziraph.com/blog/apples-to-apples-mlx-vs-llama-cpp-gemma-4) (2026-06-05) [page]
- **Base M1 16 GB**: Qwen3.5-9B 4-bit, one run per cell: decode llama.cpp 10.2-10.8 vs MLX (mlx-lm 0.32.2) 11.7-11.8 tok/s; first token on a ~1,000-token prompt 9.6 s vs 10.7 s; end-to-end MLX ~6% faster — [dawnwages](http://dawnwages.info/bajoran-engineer/2026/10/17/til-mlx-vs-llama-cpp-m1-part-1/) (2026-10-17) [page]
- M1 Pro 16 GB community figures, unmatched setups: Qwen3.5-9B Q4_K_M llama.cpp 226 tok/s prefill (572 tokens); MLX 4-bit 170 tok/s prefill at 4k on 14-core GPU — search summary that did not attribute each figure to a page; [llamaperf](https://llamaperf.com/mac/m1) is the likely source (unconfirmed) [snippet]
- M1 Pro 16 GB, Qwen3.5-9B 4-bit: MLX 30.0 vs llama.cpp 15.0 tok/s decode — [siliconscore](https://siliconscore.com/chips/m1-pro/) (up to 2026-04-27) [local-note]; conflicts with the local 21.0 tok/s llama.cpp measurement, so the April 2x gap should be treated as stale
- llama.cpp's Apple table (commit 8e672ef, 2023-11-21), LLaMA 7B Q4_0: M1 Pro 14-core 232.6 prefill / 35.5 decode; 16-core 266.3 / 36.4; Q8_0 235-270 / 22 — [llama.cpp #4167](https://github.com/ggml-org/llama.cpp/discussions/4167) [page]; old build and architecture
- ollama default on Apple silicon switched to its MLX runner for supported architectures in v0.40.0 (~2026-09) — [modelfit](https://modelfit.io/blog/ollama-0-40-0-mlx-default-apple-silicon/) [snippet]
- ollama releases (VENDOR): v0.40.26 (12-24) keeps the MLX prompt cache when a client edits a reply; v0.40.25 (12-19) MLX drafting; v0.40.23 (12-14) faster Qwen4/3.6/3.5 on Apple silicon; v0.40.22 (12-05) conversation paging to disk; v0.40.17 (11-10) Apple silicon serves concurrent requests — [ollama releases](https://github.com/ollama/ollama/releases) [page]
- M5-only: prefill/TTFT speedups of 3.3-4.1x over M4 come from the M5 GPU Neural Accelerators and need macOS 26.2+; the 19-27% decode gain is from bandwidth. VENDOR — [Apple ML Research](https://machinelearning.apple.com/research/exploring-llms-mlx-m5) (2025-11-19) [page]
- llama.cpp likewise enables the Metal tensor API on M5-family only — [LM Studio bug #2040](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/2040) [snippet]

### Inferences
- "M5 neural accelerator" speedups (Apple's, BaseRT's 6.4x) do not apply to M1 Pro. Vendor speedups quoted on M3/M4/M5 for ollama's MLX runner should not be assumed here.
- M1 Pro has about 3x the base M1's bandwidth (200 vs ~68 GB/s spec), so base-M1 absolute speeds understate it; the relative runtime comparison is weaker evidence than a same-chip test.
- For a fitting model and long agent prompts, runtime choice matters less than cache reuse.
- For reproducible work, pin llama.cpp or mlx-lm and record versions; ollama changes defaults and engines between releases.

### Gaps
- No controlled three-way comparison (same weights, quant, context) on M1 Pro.
- No matched memory-footprint or output-quality comparison across runtimes. MLX and GGUF "4-bit" files are different quantisation schemes, so quality differences confound runtime and quant.
- mlx-lm December release notes and LM Studio specifics were not retrieved.

## Q3. Prefix caching, speculative decoding, KV quantisation, flash attention, parallel slots

### Takeaway
Prefix-cache reuse is the largest gain for agent-style loops and costs nothing if the prompt prefix is byte-stable. Draft/MTP speculative decoding is unreliable on Metal (often net negative), and KV quantisation saves memory rather than time.

### Cited Findings
Prefix caching
- A 4B model on a MacBook Air: a timestamp at the top of the prompt forced re-reading 6,464 of 6,488 tokens (38.8 s wait) vs 0.18 s with the timestamp moved next to the question — [DEV](https://dev.to/vladimir_beskorovainyi/prompt-caching-one-timestamp-at-the-top-made-the-model-reread-6464-of-6488-tokens-5ec7) (2026) [snippet]
- Cache reuse corrupts benchmarks: a cached long prompt showed 0.4 s first token — [dawnwages](http://dawnwages.info/bajoran-engineer/2026/10/17/til-mlx-vs-llama-cpp-m1-part-1/) (2026-10-17) [page]; seen on this machine too (10-100x inflated prefill) — `llm-efficiency/CLAUDE.md` (2026-11-30) [local-meas]
- mlx-lm issue #980 reports broken prefix-cache reuse for hybrid/sliding-window architectures including Gemma — cited by [Ziraph](https://ziraph.com/blog/apples-to-apples-mlx-vs-llama-cpp-gemma-4) (2026-06-05) [page]; current status unknown

Speculative decoding
- M1 Max 32 GB, llama.cpp b9330, Qwen3.5-9B Q4_K_M, MTP: baseline 25.3 tok/s; draft max 2: 21.9 (76% acceptance); max 6: 19.3 (44%). Maintainer: not a bug, other Mac users report sizable speedups. 2026-12-18 follow-up on M4 Pro 24 GB (b12977): could not reproduce "always slower"; with `-ub 256` or quantised KV, MTP-3 gave 22-23 vs 11-13 baseline; regression attributed to memory pressure (follow-up #35141) — [llama.cpp #23752](https://github.com/ggml-org/llama.cpp/issues/23752) (opened 2026-05-27) [page]
- One-author laptop test: draft model made tool calls/JSON/code 1.4-1.7x faster end to end on llama.cpp; agent steps spent ~77% of time in prefill, which drafting does not touch — [Towards Data Science](https://towardsdatascience.com/speculative-decoding-makes-tool-calls-faster-agents-need-a-cache/) (Nov 2026) [snippet; fetch returned 403; hardware unknown]
- Gemma 4 26B MTP on M1 Max 64 GB: 58.2 to 72.2 tok/s (1.24x) at n_max 3, larger drafts slower; Qwen3.6-27B: best 1.04x — [llms-explorer](https://llms-explorer.com/tree/speculative-decoding-and-mtp-on-apple-silicon/) and [leanzero](https://leanzero.net/blog/llama-cpp-vs-mlx-mtp-apple-silicon) [snippet]

KV quantisation, flash attention
- ollama: `OLLAMA_KV_CACHE_TYPE` f16 (default) / q8_0 (~half memory) / q4_0 (~quarter, "more quality loss"), global, requires flash attention, which is automatic where supported; context default 4096 — [ollama FAQ](https://docs.ollama.com/faq) [page]
- **NVIDIA A100, not Apple**: llama.cpp b10753, Qwen3-8B Q4_K_M: q8_0 KV vs f16 is 90-94% throughput on 2k prompts; 91% at 32k/128 output; 78% at 32k/1,024 output; single-stream decode at 32k 66%. Its earlier post found q8_0 perplexity within f16 error bars and q4_0 0.5-1.1% worse — [sotaaz](https://sotaaz.com/post/llamacpp-server-kv-cache-quantization-en) (2026-09-17, updated 10-04) [page]
- KV bytes per token depend on architecture: llama3.1 8B 128 KiB (4 GiB at 32k, matches local measurement); hybrid/sliding-window 2026 models ~16-24 KiB (under 1 GiB at 32k) — derived from model cards [local-note]
- Multi-agent caveat: in a solver-to-verifier handoff over shared KV, 2-bit KV kept 55% of verifier accuracy but 33% of its correction rate; >=4-bit matched uncompressed — [NeurIPS 2026 listing](https://neurips.cc/virtual/2026/170674) [local-note; abstract only]

Parallel slots
- ollama `OLLAMA_NUM_PARALLEL` default 1 on most backends; on MLX/Metal unset picks a memory-based value; each slot adds context memory — [ollama FAQ](https://docs.ollama.com/faq) [page]
- **M3 Ultra, not M1 Pro**: llama.cpp 1 to 16 slots raised total throughput 2.1-2.4x for MoE models (gpt-oss-120b 85 to 207 tok/s) while per-user speed fell 95 to 14; chip J/token fell 25-30% — [Leitch, arXiv 2604.18566v3](https://arxiv.org/pdf/2604.18566) (Dec 2026 revision) [pdf]

### Inferences
- Harness rules: stable system prompt and tool list first, volatile text last, do not rewrite or trim early turns; check `prompt_eval_count` or `cache_n`.
- On 16 GB, a draft model competes for memory and the MTP verify graph grows with `-ub`; enable only after an A/B on the actual prompts. Code/JSON (high acceptance) is the plausible winning case.
- Use q8_0 KV only where KV is large (dense full-attention models, long context). On hybrid 9B models it saves a few hundred MB.
- With parallel slots on M1 Pro, expect smaller gains than M3 Ultra (less compute headroom); keep 1 slot unless a batch job needs throughput.

### Gaps
- No Metal-specific measurement of KV q8_0/q4_0 speed or accuracy, nor of flash attention on/off, was found.
- No M1 Pro measurement of speculative decoding, parallel slots or cache savings.
- Whether llama.cpp/ollama can partially reuse cache on current hybrid (recurrent-state) models after a mid-prompt edit was not established.

## Q4. Quantisation: 4, 5, 6, 8 bit for 3B-14B

### Takeaway
8-bit is within noise of full precision; 4-bit usually costs 1-3 aggregate points at 7B+ but flips 4-14% of individual answers, with tool choice and arguments degrading before JSON syntax; 3B-class is borderline at 4-bit and 2-bit collapses. Per-bit data for 5 and 6 bit on agent tasks essentially does not exist.

### Cited Findings
- Reasoning (R1-Distill-Qwen 1.5/7/14/32B), 4-bit weights: average change -2.1 / -2.1 / -1.1 / -0.4 points; 3-bit: -18.6 / -6.3 / -6.2 / -3.9; W8A8KV8 ~0 — [arXiv 2504.04823](https://arxiv.org/abs/2504.04823) (2025-04) [local-note]
- Tool use/workflow (1.5B-32B): 4-bit drops 1-3% on T-Eval/WorfBench, 10-15% on AgentBoard; Qwen2.5-3B loses up to ~50% on some agent environments; 32B stable — [ACBench arXiv 2505.19433](https://arxiv.org/abs/2505.19433) (ICML 2025) [local-note]
- Answer flips at ~4-bit: 4.15-13.62% (Llama2-7B) with accuracy change only -2.4 to +0.1 — [arXiv 2407.09141](https://arxiv.org/abs/2407.09141) (NeurIPS 2024) [local-note]
- BFCL: Qwen3-1.7B missed required tool calls ~6% to ~17% at NF4, 4B unchanged — [NeurIPS 2026 listing](https://neurips.cc/virtual/2026/171153); Qwen3-1.7B wrong-argument rate 20.8% to 26.9% at Q4_K_M — [listing](https://neurips.cc/virtual/2026/171271) [local-note; abstracts only]
- GGUF Q8_0 to Q2_K across three ~7-11B models: 3-bit to 2-bit collapse (e.g. 0.716 to 0.045) — [arXiv 2609.32042](https://arxiv.org/abs/2609.32042) (2026-09) [local-note]
- 8-bit vs 4-bit recovery from tool failures (Llama-3.1-8B, Qwen2.5-7B): sign of the gap flips with prompt and scoring rule — [arXiv 2610.07781](https://arxiv.org/abs/2610.07781) [local-note]
- 4-bit vs 8-bit Qwen agent study (29 tasks): success within noise, ~60% more output tokens at 4-bit — [arXiv 2610.32417](https://arxiv.org/html/2610.32417) [local-note]
- Qwen3.5-9B, 72 GGUF quants vs BF16: Q8_0 mean KL 0.066 (all categories <=0.028 except long documents 0.367); IQ2_M (3.4 GB) 79.3% top-1 agreement, IQ1_S (2.4 GB) 53.7% — [localbench](https://localbench.substack.com/p/qwen-3-5-9b-gguf-quality-benchmark) (2026-04-16) [page; 4/5/6-bit figures are in chart images and were not read]
- On Qwen3.6-35B-A3B, tool calling is the most quantisation-sensitive category (Q8_0 KL 0.177) — [localbench](https://localbench.substack.com/p/qwen-36-35b-a3b-gguf-quality-benchmark) (2026-04-20) [snippet]
- Quant method matters: Gemma 4 QAT ~4-bit mean KL 0.098 vs naive Q4_0 0.361 (26B-A4B), top-1 85.6% vs 70.2%. VENDOR — [Unsloth](https://unsloth.ai/docs/models/gemma-4/qat) [local-note]
- Perplexity cost of q-levels can hide task damage: similar Q2 perplexity penalties (44.7%, 47.6%) hid 3.6% vs 43.6% definition loss; Q4_K_M clean at >=1B — [arXiv 2610.04403](https://arxiv.org/abs/2610.04403) [local-note]
- Local: Qwen3.5-9B Q4_K_M decodes only 15% faster than Q8_0 (21.0 vs 18.3) and prefills slower (234 vs 269) — `llm-efficiency/README.md` (2026-11-30) [local-meas]

### Inferences
- On this machine Q8_0 of a 9B (9.5 GB) costs little speed relative to Q4_K_M; the reason to drop to Q4-Q6 is memory headroom. Q6_K (7.5 GB) is a reasonable default for a resident 9B.
- For 3-4B models doing tool calls, prefer Q6-Q8; memory is not binding at that size.
- Validate by per-decision agreement against Q8 on your own tool-call prompts, not by perplexity.
- A 4-bit model that produces more tokens can erase its speed advantage.

### Gaps
- No agent/JSON accuracy curve at 4/5/6/8-bit for any current 3B-14B model.
- The NeurIPS 2026 and several arXiv results are small-n preprints without replication.

## Q5. Grammar/schema-constrained output: tokens and accuracy

### Takeaway
With matched prompts, decoder-level constraints usually do not reduce accuracy and often improve it by eliminating parse failures; much of the measured "format tax" comes from asking for the format in the prompt. There is no good evidence that constraints by themselves save many tokens.

### Cited Findings
- 11 open models (1.7B-32B; Qwen, Gemma, Llama, SmolLM): under matched prompts and formats, constrained decoding usually matches or beats unconstrained. Qwen3.5-9B GSM8K JSON 91.2 to 91.9; LastLetter JSON 23.1 to 88.9; validity constraints gain up to 17.4%. Harm cases: schema excludes the correct form (e.g. Markdown code fence), forced reasoning openers (Qwen3.5-4B -6.6 on AIME2026), high variance with JSON few-shot (21.1 +/- 26.6) — [arXiv 2610.35328](https://arxiv.org/html/2610.35328) (v1 2026-10-26, v2 12-21) [page, partial; token table not read]
- Same paper: a two-pass "reason then reformat" pipeline nearly doubles token use — [same](https://arxiv.org/html/2610.35328) [page]
- Format-requesting instructions alone cause most of the accuracy drop; constrained decoding explains only a fraction; recent closed models show little tax; remedies: freeform then reformat, or extended thinking — [The Format Tax, arXiv 2604.03616](https://arxiv.org/abs/2604.03616) (2026-04-04) [page, abstract]
- Grammar-aware drafting can speed JSON-schema generation 1.05-1.58x with accuracy preserved. VENDOR (authors' method) — [arXiv 2611.28349](https://arxiv.org/abs/2611.28349) [snippet; platform unknown]

### Inferences
- For mundane extraction and routing: constrain with a schema, keep the schema permissive enough for valid answers, put any reasoning field before the answer field, and measure per model.
- Token savings, where they occur, come from suppressing preambles and fences; a JSON wrapper can also add tokens relative to a bare label. For classification, a constrained enum is the cheapest output.
- For reasoning models, constraining only the post-thinking segment is the safer design (consistent with both format-tax remedies).

### Gaps
- No measured output-token saving for constrained vs unconstrained on local runtimes, and no measured speed overhead of llama.cpp GBNF or ollama `format` on Metal.
- Interaction of constraints with low-bit quantisation not found.
- A search summary mentioned a study with JSON-grammar accuracy costs of 1.2 to 25.3 points (Qwen3-8B to Llama-3.1-8B) with task and schema fixed; its source could not be identified, so it is not listed as a finding. It would contradict the takeaway for some models.

## Q6. Energy per token: Apple Silicon vs cloud

### Takeaway
A fair estimate is that a single user on a Mac uses about 1 J per output token of chip energy for a ~12B model on base M1, which beats a data-centre GPU serving one request but loses several-fold to well-batched modern data-centre hardware. No M1 Pro or wall-meter measurement was found.

### Cited Findings
- **Base M1 Air 16 GB**: Gemma 4 12B, long generation 1.01 J/token (llama.cpp) vs 1.00 (MLX); short prompt 1.16 vs 1.37; GPU ~6.2-6.6 W; MLX used more CPU energy — [Ziraph](https://ziraph.com/blog/apples-to-apples-mlx-vs-llama-cpp-gemma-4) (2026-06-05) [page]; n=3
- **M3 Ultra** (powermetrics chip power, Nov 2026): gpt-oss-120b Q8 0.8 J/token at 78.6 tok/s, 62 W; Qwen3.5-397B 2.6 J. Wall power not metered (assumed 1.6-2.75x chip) — [Leitch, arXiv 2604.18566v3](https://arxiv.org/pdf/2604.18566) [pdf]
- Same paper's compiled data-centre figures (from literature, not measured by the author): 8xH100 single stream 9.8-33 J/token; saturated 2.0-3.7; B200-class 0.2-1.5 (gpt-oss-120b on B200 0.17-0.25 vs Mac 1.2-2.1 J at estimated wall). Verdict: Mac ~5x better than one-stream H100, about even with saturated H100, data centre 5-12x better on Blackwell — [same](https://arxiv.org/pdf/2604.18566) [pdf]
- GreenBench (**M4 Pro**, not M1): reports 4.4-11.6 mJ/token package energy (Llama 3.2 3B to Gemma 2 9B) using a 0.47 W average, ~0.09-0.25 J system with an assumed 10 W, and "30-40x" better than H100 against an estimated (not measured) 4 J/token — [arXiv 2608.28667v1](https://arxiv.org/html/2608.28667v1) (2026-08-24) [page]

### Inferences
- GreenBench's package figures are not credible: 0.47 W is ~13x below the GPU power Ziraph measured on a smaller base-M1 chip, and its mJ values are ~100x below other measurements. Do not cite its ratio.
- A crude M1 Pro estimate, if package power during decode is 20-30 W (assumed, not measured) at ~21 tok/s, is 1-1.5 J/token. Measuring with `sudo powermetrics` plus a plug meter would settle it.
- The relevant saving from local use for this reader is frontier subscription tokens and privacy more than energy; energy per useful task also depends on local models' higher retry/error rates.

### Gaps
- No M1 Pro J/token measurement; no wall-power measurement on any chip in the sources read.
- No per-token energy disclosure from a cloud provider for comparably small models was retrieved.
