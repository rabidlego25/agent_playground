# Small local LLMs (1B-14B) for mundane, repetitive work

Compiled 2026-12-28. Tags: [M] measured (paper/benchmark), [S] self-reported or vendor claim, [A] anecdote, [D] official docs. Depth: "fetched" = page fetched, read through the fetch tool's summariser (not verbatim by me); "read" = I read extracted text directly (partial for long papers); "snippet" = search-result summary only, treat numbers as unverified. arXiv IDs encode year-month (2609 = Sep 2026). No local model was run.

## Q1. How do small models compare with frontier models, task by task?

### Takeaway
Small models are near frontier on schema-shaped extraction from short text and on short, structured tool calls; they are far behind on unaided code editing and multi-step chains. For classification with labelled history, a classical or fine-tuned encoder model beats a prompted LLM of any size in the two studies found.

### Cited Findings

Extraction to JSON
- [M, fetched, 2026-04-28] Structured Output Benchmark, value accuracy / perfect-response rate / omission proxy (1 - path recall, my derivation via the fetch tool): Phi-4 14B 0.787 / 0.452 / 3.9%; Schematron-8B 0.731 / 0.370 / 2.4%; Ministral-3-14B 0.700 / 0.368 / 10.2%; GPT-5.4 0.798 / 0.469 / 1.2%; Claude Sonnet 4.6 0.779 / 0.442 / 2.5%. Every model, frontier included, gets fewer than half of records fully right on this set — [arXiv 2604.25359](https://arxiv.org/html/2604.25359v1)
- [M, read, 2026-09-20] Single-author, 14 small tasks, 0.6B-4B: constrained decoding raised schema validity from 78.6-100% to 100% on all five models; content accuracy went e.g. Llama 3.2 3B 0.777 -> 0.991, Llama 1B 0.771 -> 0.929-0.986; multi-step function-calling failures (missing call) were not fixed. Very small task set — [arXiv 2609.23742](https://arxiv.org/pdf/2609.23742)
- [M, snippet, 2026-05] Domain-trained SLM for contract extraction: micro-F1 0.842, 0.022 above the best frontier baseline. Trained model, not stock — [arXiv 2605.05532](https://arxiv.org/pdf/2605.05532)
- [S, snippet, 2026-10-27] Vendor case study: fine-tuned Qwen2.5 7B scored 30.8 vs 30.5 for its teacher model on a custom rubric — [Red Hat/Atos](https://developers.redhat.com/articles/2026/10/27/smaller-model-sharper-insights-how-atos-approached-structured-outputs)

Classification, routing, email/ticket triage
- [M, fetched, 2026-10-22] IT ticket routing, 1,000 tickets, few-shot accuracy: Claude Haiku 4.5 0.477, GPT-4o-mini 0.459, Qwen2.5-7B 0.447, Llama-3-8B 0.255. DistilBERT 0.879, TF-IDF+logistic regression 0.847 (trained on 33,486 labelled tickets; LLMs saw label names and at most 24 examples). No Sonnet/Opus-class model tested — [arXiv 2610.31657](https://arxiv.org/html/2610.31657)
- [M, fetched, undated repo, (c) 2026] PubMed sentence classification, macro-F1: fine-tuned BiomedBERT 0.852; SetFit 2,560 labels 0.825; TF-IDF 0.806; Qwen2.5-14B zero-shot 0.775; Qwen2.5-7B zero-shot 0.703, few-shot 0.672. The 7B took ~470-1,000 ms/sentence on a T4; BiomedBERT 1.9 ms. Frontier comparison not completed. Also: batching 20 items per prompt misaligned answers and was discarded — [PeterAI-del repo](https://github.com/PeterAI-del/small-models-vs-llms-pubmed-rct)
- [M, fetched, 2026-04-14] Llama 3.2 3B as local router on coding-agent-like workloads: ~12% of edit-heavy requests answered locally would have benefited from the cloud model; intent extraction to JSON failed to parse on most samples. Limits: 10 synthetic samples per class, the "cloud" model was Gemma 3 4B judged by itself — [arXiv 2604.12301](https://arxiv.org/html/2604.12301)
- [A, snippet, 2026-04-03] Blog email triage: Qwen 2.5 Coder 7B on 276 emails, 93% average self-confidence; accuracy not verified — [mikesshinyobjects](https://mikesshinyobjects.tech/posts/2026/2026-04-03-email-triage-local-model-wins/)

Tool calls / short agent steps
- [M, fetched abstract, 2026-05-01] AgentFloor, 30 deterministic tasks, 16 open models 0.27B-32B plus GPT-5, 16,542 runs: small and mid-size models suffice for much short-horizon structured tool use; frontier keeps an edge on long-horizon planning; best open model (up to 32B, so not a 16 GB guarantee) matches GPT-5 in aggregate. Per-tier numbers not obtained — [arXiv 2605.00334](https://arxiv.org/abs/2605.00334)

Simple code edits
- [M, fetched (first 100k chars), 2026-04] Aider polyglot Pass@2: Qwen2.5-Coder 14B alone 8.9 vs DeepSeek-V3 56.0, R1 67.6. As an "applier" of a large model's edit sketch, R1 + fine-tuned 14B reached 75.1 with ~19% lower cost; V3 + 14B 54.2 (about equal to V3 alone). Qwen2.5-Coder 7B in an example edited the target methods but omitted or mis-edited related functions; small appliers degrade sharply with code length — [arXiv 2604.19201](https://arxiv.org/html/2604.19201v1)

Commit messages
- [M, fetched, 2024-08-05] 22 practitioners preferred a Llama3 8B pipeline (diff plus deterministic change list plus filtered context) over a GPT-4 baseline (OMG) 46% vs 34%; GPT-4 won on conciseness. Older than the preferred window — [arXiv 2408.02502](https://arxiv.org/html/2408.02502v1)
- [M, snippet, 2026-07] QLoRA Mistral-7B: 98% format compliance, judge score 3.68/5, only 50 samples, no frontier comparison — [arXiv 2607.17532](https://arxiv.org/html/2607.17532v1)

Summarising (files, search results, logs, test output, notes)
- [M, snippet, 2026-08] Audit of Apple's ~3B on-device model: 86.2% of 310 summaries grounded (best small model tested), 18% refusals of benign summarisation inputs — [arXiv 2608.23663](https://arxiv.org/pdf/2608.23663v1)
- [M, snippet, 2026-05] Clinical summaries: Llama-3.2-3B 26 hallucinations, Llama-3.1-8B 29, prompted only; single domain — [arXiv 2605.28910](https://arxiv.org/html/2605.28910)
- [A, fetched, 2026-12-15] Claude Code hook experiment: head+tail truncation kept 12 of 28 critical lines; a compression tool with a small local model (8k context, model unnamed) found 7/7 facts vs 5/7 without — [ltcook-pantry #17](https://github.com/markur4/ltcook-pantry/issues/17)
- [A, snippet, 2026] Seeded Playwright failures: llama3.2 3B 85% on 20 failures, same as a signals-only rule set; worse than rules on test bugs (2/5 vs 5/5) — [PR](https://github.com/SatishEppili/ai-sdet-portfolio/pull/2)
- [A, snippet, 2026] Single-author triage replay counted missed real findings (4/27 and 7/42) even for a 35B model and advised against deployment — [model-testing #219](https://github.com/dvystrcil/model-testing/issues/219)

Context compression before a frontier call
- [M, snippet, 2026-08] Paritok-4B, a purpose-trained 4B compressor, kept 25.7% of context (gpt-4.1-mini 50.2%, gpt-5 61.9%); measures comprehension, not end-to-end cost — [arXiv 2608.24188](https://arxiv.org/pdf/2608.24188)
- [M, fetched abstract, 2026-09] Same gateway in real Claude Code/Codex sessions: tool-schema filtering was the only unambiguously positive lever; content compression saved ~2% of the cache-priced prefix per turn, compounding with turn count (~3350*N^2 tokens measured). Single-shot quality retention (86.5% of SWE-bench quality) is not a session cost argument — [arXiv 2609.22114](https://arxiv.org/abs/2609.22114); the fetch tool noted the listed submission date conflicts with the ID. A search summary of the same paper said the per-task cost sign flips run to run (snippet).
- [M, fetched, 2026-04-14] 3B local routing + prompt compression: 45-79% fewer cloud tokens across four synthetic workloads; quality gap concentrated in routed explanation/chat requests — [arXiv 2604.12301](https://arxiv.org/html/2604.12301)

Transcription clean-up
- [M, fetched abstract, 2026-10-21] Text-only LLM correction broke 13-32% of already-correct transcripts; with audio grounding 1-3%. Model was Gemini 2.5 Flash, not a small one — [arXiv 2610.30385](https://arxiv.org/abs/2610.30385)
- [M, snippet, 2026] LLM correction cut WER on disordered speech (up to 46-53% relative) — [CMU impact lab](https://cmu-impactlab.org/publications/llm_based_post_asr_error_correction_for_disordered_speech/)

Embedding, retrieval, reranking
- [S, snippet, 2025-06] Qwen3 reranker over top-100 from the 0.6B embedder: MTEB-R 65.80 (0.6B reranker) vs 69.76 (4B), both improving on embedding alone — [arXiv 2506.05176](https://arxiv.org/pdf/2506.05176), [repo](https://github.com/QwenLM/Qwen3-Embedding)
- [S, snippet, 2026] qwen3-embedding:0.6b 64.33 (MTEB multilingual) vs nomic-embed-text v1.5 62.28 (English v1): different benchmark versions, not comparable — [morphllm](https://www.morphllm.com/ollama-embedding-models)

### Inferences
The map (my judgement from the evidence above; grades are not measured thresholds, and none were tested on qwen2.5/llama3.1/mistral on the reader's data):

| Task | Grade | Basis / required check | Evidence strength |
|---|---|---|---|
| Embedding for retrieval, reranking | Safe (dedicated embedder/reranker, not a chat model) | spot-check recall on own queries | weak for code search |
| Commit message draft | Safe with check | feed diff plus deterministic file/symbol list; human skim | moderate, old |
| Extract few fields from short text to JSON | Safe with check | schema-constrained decoding, verbatim-substring check, required-field and count check | good |
| Fixed-label tagging of notes/email, no labelled history | Safe with check, only where a wrong label is cheap | abstain label, agreement with a second predictor | moderate, accuracy can be low |
| Classification with labelled history | Use TF-IDF/SetFit/encoder, not an LLM | held-out set | good (two studies) |
| Gist of a file/search result to decide what to open | Safe with check | output must cite paths/line numbers, checked by script; never treat "nothing found" as proof | weak |
| Log / test-output triage | Deterministic filter first; small model only to annotate | keep raw lines and file path; never let it be the only reader | weak |
| Context compression before a frontier call | Do not use a stock 7B for this; unproven | prefer selection (grep, line ranges) over rewriting | moderate |
| Transcript clean-up | Safe with check for punctuation/casing; do not allow word changes unsupervised | reject diffs that change words/numbers | indirect |
| Renaming, formatting | Do not use an LLM | LSP rename, formatter, codemod, sed | by construction |
| Simple code edit, unaided | Do not (<=14B), except tiny single-location edits with tests | tests + diff review | good |
| Applying a frontier-written edit sketch | Possible with check; a 7B is below what was shown to work (fine-tuned 14B) | parse, tests | moderate |
| Multi-step agent loop, planning | Do not | - | good |

- "Safe" for a generic 7B-8B is rarely supported: many positive results use fine-tuned or purpose-trained models.
- qwen2.5 7B is the best-supported of the three local models in these sources; Llama-3-8B did much worse on ticket routing (different checkpoint from 3.1).

### Gaps
- No controlled small-vs-frontier study found for file/search-result summarising, log/test triage omission rates, renaming, or local-vs-API reranking inside a coding agent.
- No measurement of llama3.1 8B or mistral 7B on most of these tasks.
- Frontier baselines in several papers are older or small (GPT-4, GPT-4o-mini, Haiku 4.5, DeepSeek-V3).

## Q2. Are small models sufficient for most agent sub-tasks?

### Takeaway
The headline claim is a position paper with estimates, not measurements. Measured work supports a narrower version: short structured steps yes, long-horizon planning and unaided code editing no.

### Cited Findings
- [S, fetched, v1 2025-06-02, v3 2026-09-22] NVIDIA-authored position paper: SLMs are sufficient and more economical for many agent invocations; estimates that "about 60%" (MetaGPT), "about 40%" (Open Operator), "about 70%" (Cradle) of LLM queries could be handled by *appropriately specialized* SLMs. These are author assessments, not replacement experiments — [arXiv 2506.02153v3](https://arxiv.org/html/2506.02153v3)
- [M, fetched abstract, 2026-05] AgentFloor supports sufficiency for short-horizon structured tool use; not for sustained planning — [arXiv 2605.00334](https://arxiv.org/abs/2605.00334)
- [M, fetched, 2026-04] Against: 14B alone at 8.9 Pass@2 on Aider polyglot — [arXiv 2604.19201](https://arxiv.org/html/2604.19201v1)
- [M, fetched, 2026-04] A 3B gave acceptable handling for a sizeable share of requests (router labelled 50-80% trivial), but quality losses appeared where routed — [arXiv 2604.12301](https://arxiv.org/html/2604.12301)
- [M, snippet, 2026-05] On a 369-field financial schema all tested models, frontier included, produced 0% valid output (difficulty is not only size) — [ExtractBench summary](https://alanhou.org/blog/arxiv-extractbench-a-benchmark-and-evaluation-methodology/)

### Inferences
- "Sufficient" in the position paper depends on fine-tuning per task; a user running stock ollama 7-8B models should not read 40-70% as applying to them.
- The models in the positive agent benchmarks go up to 32B, beyond a 16 GB M1 Pro's practical range.

### Gaps
- No direct experimental test of the 40-70% estimates found. I did not locate a dedicated published rebuttal (search surfaced only commentary).

## Q3. Failure modes and cheap checks

### Takeaway
Schema constraints fix form, not content. The dangerous failures (omission, confident wrong value) carry no usable signal in the model's own confidence, so checks must be external.

### Cited Findings
- [M, fetched, 2026-04] Valid JSON is not correct: GPT-5.4 99.97% JSON pass, 0.486 perfect response on one slice (snippet); unified leaderboard 0.993 vs 0.469 (fetched) — [arXiv 2604.25359](https://arxiv.org/html/2604.25359v1)
- [M, fetched, 2026-10] All prompted LLMs overconfident (raw ECE 0.332-0.594); GPT-4o-mini few-shot reported confidence 1.000 on every ticket at 0.459 accuracy. Recalibration lowered ECE to 0.014-0.049 but barely changed ranking. Agreement between predictors did rank errors (AUROC 0.59-0.77 LLM-only; 0.69-0.84 including TF-IDF) — [arXiv 2610.31657](https://arxiv.org/html/2610.31657)
- [M, fetched abstract, 2026-08] ~3B on-device model: self-confidence AUROC 0.47; no single-generation signal above 0.68; 69% confabulation on false-premise questions; a consistency wrapper cut confident confabulation 75% -> 3% and raised selective accuracy 43% -> 83% at a tunable cost — [arXiv 2608.23663](https://arxiv.org/abs/2608.23663)
- [M, snippet, 2025-05] Self-consistent errors (same wrong answer across samples) evade consistency-based detectors and do not shrink with model scale; cross-model probing helps — [arXiv 2505.17656](https://arxiv.org/pdf/2505.17656)
- [M, snippet, 2026-08] A 14B writing answer sets greedily had recall 0.507; omissions outnumbered over-inclusions ~10:1; reviewers could not locate the specific missing members — [arXiv 2608.01000](https://arxiv.org/html/2608.01000)
- [M, snippet, 2026-12] Tool-agent silent failures: self-review by the same reasoning model had the lowest recall; rule check + cross-check reached 84.7% recall at 15% false positives (exploratory) — [arXiv 2612.26750](https://arxiv.org/pdf/2612.26750v1)
- [A, snippet, 2026] 7B-14B models in a recon triage labelled 20-53 live hosts "dead" (silent false negatives) — [sn1persecurity](https://sn1persecurity.com/wordpress/llm-recon-triage-benchmark/)
- [D, snippet] ollama accepts a JSON schema in the `format` field (and `response_format` on the OpenAI-compatible endpoint) — [ollama docs](https://docs.ollama.com/capabilities/structured-outputs)
- [D, fetched] Ollama's Anthropic endpoint does not support `tool_choice`, so a tool call cannot be forced that way — [ollama docs](https://docs.ollama.com/api/anthropic-compatibility)
- [M, snippet, 2026] A 0.5B model traded required-call accuracy against abstention; grammar constraints removed invented parameters but wrong-but-valid tool choice remained — [arXiv 2610.34582](https://arxiv.org/pdf/2610.34582)

### Inferences
Cheap checks by failure:
- Malformed output: constrained decoding / schema validation (near-total fix).
- Invented values: require each extracted value to be a substring of the source; verify cited paths and line numbers exist.
- Omissions: compare counts against a regex/parser count (errors, FAIL lines, files); this is the main check that sees what is missing. Sampling twice will not reveal a consistently skipped item.
- Wrong label: second predictor of a different kind (TF-IDF or a different model family) and escalate on disagreement; do not threshold on self-reported confidence.
- Bad edits: parser/compiler, tests, and a diff-scope limit.
- Offer an explicit "unsure" option, but measure it; none of these sources shows a stock 7B abstaining reliably.

### Gaps
- No direct study found of two-sample self-consistency for silent extraction omissions in 7B-class models.

## Q4. Tools and patterns for handing work from a frontier coding agent to a local model; maturity; terms

### Takeaway
Three routes exist: MCP servers wrapping ollama (hobby-grade), pointing all of Claude Code at ollama (works, but it replaces Claude and Anthropic does not support it), and hooks or shell CLIs (the most controllable). No independent measurement of subscription tokens saved by any of them was found.

### Cited Findings
Whole-session redirect
- [D, fetched] ollama: `ollama launch claude`, or `ANTHROPIC_BASE_URL=http://localhost:11434` plus dummy token; local models need 64k+ context — [ollama Claude Code page](https://docs.ollama.com/integrations/claude-code). The older ollama blog said at least 32k (snippet) — [ollama blog](https://ollama.com/blog/claude)
- [D, fetched] Subset of the Messages API: no count_tokens, tool_choice, prompt caching, PDFs, citations — [ollama compatibility](https://docs.ollama.com/api/anthropic-compatibility)
- [D, fetched] "Anthropic doesn't endorse, maintain, or audit third-party gateway products, and doesn't support routing Claude Code to non-Claude models through any gateway." With a gateway credential set, the subscription and its limits are not used; setting only `ANTHROPIC_BASE_URL` keeps the claude.ai login as active credential — [Claude Code gateway docs](https://code.claude.com/docs/en/llm-gateway)
- [D, fetched] Legal page: OAuth is for ordinary use of Claude Code and native Anthropic apps; third-party developers may not offer Claude.ai login or route requests through Free/Pro/Max credentials; advertised limits assume ordinary individual usage — [legal and compliance](https://code.claude.com/docs/en/legal-and-compliance)
- [A/press, snippet, 2026-02-20] Anthropic clarified that subscription OAuth tokens may not be used in third-party tools; enforcement reported through April 2026, dates vary by source — [The Register](https://assets.theregister.com/2026/02/20/anthropic_clarifies_ban_third_party_claude_access/)

MCP delegation
- [S, fetched, undated, 4 commits, 27 stars] OllamaClaude: 11 tools including file-reading ones (model reads the file, Claude sees only the answer); "up to 98.75%" saving is one arithmetic example (~4,000 vs ~50 tokens), not a benchmark; calls take 60-180 s with gemma3:12b — [Jadael/OllamaClaude](https://github.com/Jadael/OllamaClaude)
- [S, snippet] Similar small projects, no measurements: [ollama-mcp-server](https://github.com/Shahriar-Hossein/ollama-mcp-server), [claude-delegate-local-mcp](https://glama.ai/mcp/servers/ComputerSaysNull/claude-delegate-local-mcp)

Hooks
- [D, read via grep of the .md] `PostToolUse` `updatedToolOutput` "replaces the tool's output with the provided value before it is sent to Claude" (must match the tool's output shape); the tool has already run. `PostToolUseFailure` cannot replace output. Hook types include command, http, mcp_tool, prompt (Claude model), agent — [hooks docs](https://code.claude.com/docs/en/hooks.md)
- [A, fetched, 2026-12-15] Hook rewrite verified working (~57 ms per call), full output recoverable from a file; the test rule dropped a needed line; real savings unmeasured — [ltcook-pantry #17](https://github.com/markur4/ltcook-pantry/issues/17)
- [A, fetched, 2026-12-22, data 12-05..12-11] One user's logs: ~8.4M characters of tool output; test/build runs only 4% of shell output; shell file reads 37%. Lesson: measure before building a log compressor; read line ranges — [dev.to](https://dev.to/fortitudeomnis/i-nearly-wrote-a-hook-to-trim-my-claude-code-test-logs-then-i-counted-1j8)
- [S, snippet] Deterministic (no-model) output trimmers: [trimhook](https://github.com/Allan-Nava/trimhook), [l0-compressor](https://github.com/fabriziosalmi/l0-cache) (claims 50-80%)

CLIs and local-first agents
- [D, fetched] `llm` supports schemas (`--schema`, `--schema-multi`), saved templates and SQLite logging; schema support for local models comes via plugins — [llm schemas](https://llm.datasette.io/en/stable/schemas.html); ollama via the llm-ollama plugin, release 0.9.0 dated 2025-03-04 (title-only snippet; I believe it added schema support, unverified) — [simonwillison.net](https://www.simonwillison.net/2025/Mar/4/llm-ollama-090)
- [A, snippet, 2026] Aider uses text edit blocks and tolerates weaker models; OpenCode, Goose, Cline generally need native tool calling; default context is a common cause of local tool-call failure (raise num_ctx to 16k-64k) — [llmconfigurator](https://llmconfigurator.com/en/blog/best-agent-harness-for-local-llms), [aifoss](https://aifoss.dev/blog/opencode-self-hosted-setup-guide-2026/)

### Inferences
- For a Pro user, the pattern that saves usage without quality risk is narrow: a script or `llm` command that does bulk, per-item work outside Claude's context and returns a small, checked result. Claude calling it through Bash is ordinary tool use; I found nothing in the terms restricting that. This is my reading, not legal advice.
- A full redirect to ollama saves all usage only by not using Claude; with 64k context on 16 GB it is unlikely to be usable for real repo work (not measured here).
- A hook or MCP server that reads files itself saves tokens only if Claude does not then re-read them to verify.

### Gaps
- No measured, independent before/after subscription usage for any delegation setup.
- I did not check MCP server maintenance status beyond one repo, or LM Studio wrappers at all.
- Whether `prompt` hooks can be backed by a local model: docs excerpt says "a Claude model"; not verified further.

## Q5. When is a script, regex or classical model better than a small LLM?

### Takeaway
Whenever the rule can be written down, or a few thousand labels exist. Deterministic tools cost no tokens, do not omit silently in the same way, and are orders of magnitude faster.

### Cited Findings
- [M, fetched] TF-IDF+LR 0.847 vs Qwen2.5-7B 0.447 on ticket routing; at a calibrated threshold TF-IDF auto-routed 70.5% at 95.0% accuracy — [arXiv 2610.31657](https://arxiv.org/html/2610.31657)
- [M, fetched] TF-IDF 0.806 vs Qwen2.5-7B zero-shot 0.703 (PubMed) — [repo](https://github.com/PeterAI-del/small-models-vs-llms-pubmed-rct)
- [M, snippet, 2026-04] Logs: LLM used only offline to mine regex masks, then Drain parses: 97.6% parsing accuracy over 16 datasets, ~100x faster than per-line large-LLM parsing (authors' claim) — [DeepParse, arXiv 2604.20553](https://arxiv.org/html/2604.20553v1)
- [S, snippet, 2026-05-28] Red Hat LogAn: Drain templates first, small model classifies one line per cluster; ~10-12 s flat with data size — [Red Hat](https://developers.redhat.com/articles/2026/05/28/logan-large-scale-log-analysis-small-language-models)
- [A, snippet] Rules tied a 3B on test-failure triage (85%) — [PR](https://github.com/SatishEppili/ai-sdet-portfolio/pull/2)

### Inferences
- Order of preference: tool flags that shrink output (quiet modes, `--stat`, failing-tests-only) -> grep/parsers -> trained classical model -> small LLM -> frontier.
- Good hybrid: have the frontier model write the regex/script once, then run it forever.
- Renaming, formatting, deduplication, counting, date/ID extraction belong to deterministic tools.

### Gaps
- No head-to-head for renaming/formatting (not a studied question).

## Q6. Review costs: when does checking cost more than doing?

### Takeaway
Delegation pays only when verification is mechanical or much shorter than the input. If Claude must read the same material to check the result, delegation costs more than doing it directly, and LLM-as-checker cascades can hide their own errors.

### Cited Findings
- [M, read, 2026-09-04] Cheap-student/verifier cascades (Qwen2.5 0.5B-32B, GSM8K and hard MATH): share of wrong student answers the verifier accepts grows from 0.12 to 0.55 as the student gets stronger (fixed verifier); a frontier verifier cuts it to ~0.05 but escalates 46% of hard-MATH queries vs a 39% true error rate; with fine-tuning on rejects, the dashboard read ~3% error while true error reached 32% — [arXiv 2609.01345](https://arxiv.org/pdf/2609.01345)
- [A, snippet] Unit-cost model: cheap call 1, strong 20, judge 10 gives 19 vs 20 baseline, i.e. almost no saving — [rajatpandit.com](https://rajatpandit.com/ai-engineering/model-routing-cascades-cheap-model-first-escalate/)
- [M, fetched, 2026-04] Draft-then-cloud-review was one of seven tactics; it helped only as part of the full set on RAG-heavy loads (51%), while edit-heavy loads did best with routing+compression alone — [arXiv 2604.12301](https://arxiv.org/html/2604.12301)
- [M, snippet, 2026-08] At list prices a gpt-5 compressor cost more than the downstream tokens it saved; self-hosted compression breaks even below ~$2.23 per million tokens — [arXiv 2608.24188](https://arxiv.org/pdf/2608.24188)

### Inferences
- Break-even per item: delegate if (tokens to issue call + read result + verify) + P(escalate or redo) x (direct cost) < direct cost. Commit messages for a diff Claude already has in context fail this: writing them directly is a few dozen output tokens, and reviewing a local draft costs about as much.
- Delegation wins when input is large and never enters Claude's context, output is small, checks are scripted, and errors are cheap (bulk tagging, first-pass filtering with sampled audit).
- Audit a random sample against frontier or human labels periodically, outside the loop's own verifier.
- Local latency (60-180 s per call reported for 12B on a single GPU) is a second cost.

### Gaps
- No study found measuring frontier tokens spent reviewing local output in a coding agent. This is measurable locally from session logs.
- The verifier-cascade evidence is from maths tasks; transfer to extraction or triage is untested.
