# Division of work between a frontier cloud LLM and a smaller local LLM (compiled 2026-12-28)

Read-depth tags: [FULL] = full-text HTML/blog fetched, [FULL-part] = only part of a long page, [ABS] = abstract page only, [SNIP] = search-result summary only. All fetches went through a summarising fetch tool, so wording is paraphrase; check exact numbers against the source before quoting. "Authors" means the authors' own claim. Unless a finding says "independent", it has not been replicated that I found.

## 1. Local-remote collaboration protocols (Minions and follow-ups)

### Takeaway
MinionS (cloud decomposes, local reads chunks in parallel, cloud aggregates) recovered 97.9% of GPT-4o accuracy at about 1/5.7 of the API cost with an 8B local model on long-context QA, and 91-93% with 3B models; the simple chat protocol degrades much faster with weak models. Later coding-agent results split: large savings in one harness (Delegent), and higher cost than frontier-alone in another (local-worker delegation).

### Cited Findings
- Protocols: Minion is free-form chat where only the local model sees the document. MinionS has the remote model write code that creates (instruction, chunk) jobs, the local model runs them in parallel, abstentions are filtered, and the remote aggregates or starts another round. Datasets: FinanceBench (64 items, ~143K tokens), LongHealth (400, ~120K), QASPER (500, ~54K), with distractor documents added to the last two. Feb 2025, ICML 2025, arXiv:2502.15964 [FULL-part] — [Minions](https://arxiv.org/html/2502.15964)
- Accuracy / $ per query, macro (authors): remote-only GPT-4o 0.724 / $0.233; local-only Llama-8B 0.444, Llama-3B 0.213, Qwen-3B 0.140, Llama-1B 0.038; Minion Llama-8B 0.630 / $0.008, Llama-3B 0.518 / $0.010, Qwen-3B 0.236 / $0.028; MinionS Llama-8B 0.709 / $0.042, Llama-3B 0.662 / $0.052, Qwen-3B 0.676 / $0.039. Headline: Minion 30.4x cheaper at 87% of remote accuracy; MinionS 5.7x cheaper at 97.9% — [Minions](https://arxiv.org/html/2502.15964)
- Per dataset MinionS-8B vs remote-only: FinanceBench 0.804 vs 0.826; LongHealth 0.740 vs 0.748; QASPER 0.582 vs 0.598 — [Minions](https://arxiv.org/html/2502.15964)
- Remote tokens, thousands in/out per query: FinanceBench remote-only 103.04/0.32, MinionS-8B 15.99/1.29, Minion-8B 0.88/0.46; LongHealth 120.10/0.07 vs 18.96/0.65; QASPER 54.40/0.09 vs 5.10/0.61. MinionS-3B on FinanceBench 24.67/1.77 — [Minions Table 6](https://arxiv.org/html/2502.15964)
- Small-model failure modes (authors): splitting multi-part instructions raised small-model performance by ~56 points; growing context from <1K to >65K tokens cost ~13% on a simple extraction task. More jobs and samples per task raise remote cost and reverse in benefit beyond ~16 — [Minions](https://arxiv.org/html/2502.15964)
- Qwen-7B appears only in one MinionS row (QASPER remote tokens 3.44/0.61); the parts read show no 7B accuracy — [Minions](https://arxiv.org/html/2502.15964)
- Hazy Research retrospective, 2026-05-15 (same group): restates the Minions figures (Minion 87.9%); says open-weight 4B-32B models were capable enough for personal-AI work by late 2025; coding and browser agent tasks still favour cloud; releases OpenJarvis v1.0 [FULL] — [Retrospective](https://hazyresearch.stanford.edu/blog/2026-05-15-minions-to-openjarvis-retrospective)
- Intelligence per Watt (authors, v1 Nov 2025, v7 Oct 2026, arXiv:2511.07885): local models answered 88.7% of 1M single-turn chat/reasoning queries; coverage rose 23.2% to 71.3% (2023-2025) [ABS] — [IPW](https://arxiv.org/abs/2511.07885). The retrospective says this coverage used local models up to 20B active parameters — [Retrospective](https://hazyresearch.stanford.edu/blog/2026-05-15-minions-to-openjarvis-retrospective)
- Delegent (arXiv:2611.33098, 2026-11-24; frontier leads, local subagents, on Claude Code; authors) [FULL]: GPT-6.1-Sol frontier with Qwen3.8-27B or MiniCPM5-2B local, against a cached frontier-only baseline ($2/M uncached, $0.10/M cached, $10/M output). Qwen: SWE-bench Verified 46/50 both arms at 44% of frontier cost; SWE-bench Pro 63/75 both at 37%; DeepSWE 29/50 both at 33% ($2.11 to $0.70); search 663/694 both at 41%. MiniCPM-2B: 47, 62, 30 solved at 53%, 44%, 34%. No confidence intervals — [Delegent](https://arxiv.org/html/2611.33098v1)
- Delegent, weak workers: alone on 30 DeepSWE tasks Qwen-27B solved 5 and MiniCPM-2B solved 0, yet as subagents both held task success; the 2B mostly needed more local calls (106 vs 82 per task). Without the delegation instruction the 2B lost tasks (22 solved) and cost rose to 51-55%. With Claude Opus 5.5 as frontier, cost fell only to 69% — [Delegent](https://arxiv.org/html/2611.33098v1)
- "Beyond Benchmarks" (arXiv:2610.34241, 2026-10-25; Claude Opus 5.5 parent in Claude Code, local workers on a 32 GB M1 Pro with heavy swap for the second suite) [FULL]: frontier list-price $ per verified success: direct $0.136 (15/15) vs delegation $0.214 (12/15) and $0.199 (14/15); second suite direct $0.153 (45/45) vs Nemotron Cascade 2 delegation $1.313 (12/45, 11 of them substitutions) and Qwen3-Coder-30B delegation 0/45. Small synthetic TypeScript tasks, not preregistered, spend-limit protocol deviation — [Beyond Benchmarks](https://arxiv.org/html/2610.34241)

### Inferences
- Computed from Table 6, FinanceBench: MinionS-8B cuts remote input 6.4x but raises output 4x. Weighting output at 5x input gives ~4.7x, not 6.4x.
- MinionS works where the task is "find facts in independent chunks". It transfers to a 7B-8B laptop model mainly for that shape. The paper's costs exclude local latency; 100K+ tokens of local reading per query (more with repeated samples) is minutes of laptop prefill.
- Delegent and Beyond Benchmarks disagree in sign. Plausible causes: task size (long tasks with much reading benefit; Delegent says ~11% of tasks under 25 frontier calls cost more), write-capable implementation delegation requiring frontier review, and failed local artifacts. Neither isolates this.

### Gaps
- No Minions accuracy for 7B-class models found, and no independent replication of the Minions numbers.
- A December 2026 student study (Gemini Flash supervising Qwen3 4B/27B on LongHealth) turned up only as a search snippet with no verified URL; not used.

## 2. Routing and cascades

### Takeaway
Headline savings (2x to 98%) come from API-to-API setups; a 2026 benchmark finds many routers no better than always using the best single model. Confidence-based escalation from small models works on some tasks and fails on others, mainly when the small model is confidently wrong.

### Cited Findings
- FrugalGPT (May 2023, arXiv:2305.05176; authors): learned cascade matches GPT-4 at up to 98% lower cost, or +4% accuracy at equal cost [ABS] — [FrugalGPT](https://arxiv.org/abs/2305.05176)
- RouteLLM (Jun 2024, v4 Feb 2025, arXiv:2406.18665; authors): preference-trained routers cut cost >2x in some cases without quality loss and transfer to swapped model pairs [ABS] — [RouteLLM](https://arxiv.org/abs/2406.18665)
- AutoMix (Oct 2023, v5 Jan 2025, arXiv:2310.12963; authors): few-shot self-verification by the small model plus a POMDP router, >50% compute cost cut at similar performance; authors note self-verification is noisy [ABS] — [AutoMix](https://arxiv.org/abs/2310.12963)
- LLMRouterBench (Jan 2026, ACL 2026 Findings, arXiv:2601.07206; independent of the router authors): many routers perform similarly; several, including commercial OpenRouter, do not reliably beat Best Single; large gap to oracle [SNIP] — [LLMRouterBench](https://arxiv.org/abs/2601.07206). "The Routing Plateau" (arXiv:2606.07587) reports kNN stays competitive [SNIP] — [Routing Plateau](https://arxiv.org/html/2606.07587)
- Unified routing+cascading (arXiv:2410.10347; authors): up to +8% on RouterBench and +14% on SWE-bench over routing or cascading alone [SNIP] — [Dekoninck et al.](https://arxiv.org/pdf/2410.10347)
- "Who Pays for Efficient Inference?" (2026-10-16, arXiv:2610.23249): 72 configurations, 42,288 predictions; at 50% escalation confidence beats random on reading comprehension and topic classification but not on MMLU-ProX-Lite, where small models stay confident while wrong; per-language disparity up to 30.33 points [ABS] — [Who Pays](https://arxiv.org/abs/2610.23249)
- Verbalized confidence, eleven 0.5B-14B models (Aug 2026, arXiv:2608.05064): 8 of 22 model-task pairs hit a temperature-scaling ECE floor; Platt scaling brings ECE to ~0.02, yet only 3 pairs can be certified to answer unaided at a 20% risk budget and none at 10% (ARC-Challenge, TruthfulQA; 200-question calibration set) [ABS] — [Certified Deferral](https://arxiv.org/abs/2608.05064)
- Educational scoring cascade (Mar 2026, NCME 2026, arXiv:2604.19781): small-model confidence AUROC ranges from 0.857 to near-degenerate; best cascade kappa 0.802 vs 0.819 large-only at 76% lower cost and 61% lower latency. These "small" models appear to be cloud API models, not local 7B [ABS] — [Scoring cascade](https://arxiv.org/abs/2604.19781)
- LLM Shepherding (Jan 2026, v2 Sep 2026, arXiv:2601.22132; authors): buy a 10-30% prefix "hint" from the large model and let the small one finish; 42-94% cheaper than large-only, up to 2.8x cheaper than routing/cascade baselines at matched accuracy on GSM8K, CNK12, HumanEval, MBPP. Model sizes not visible [ABS] — [Shepherding](https://arxiv.org/abs/2601.22132)

### Inferences
- Better calibration (ECE) does not improve ranking of right vs wrong answers; monotone rescaling leaves AUROC unchanged (stated in 2608.05064). So a 7B model's escalation signal needs to be measured per task (AUROC on a labelled sample), not fixed by temperature.
- A verifiable check (tests, schema, grounding in source) is a better escalation trigger than self-confidence where one exists (see section 3, clinical notes).
- Under a usage-limited subscription, a cascade's saving is the fraction of queries never sent; there is no per-query price signal.

### Gaps
- No independent study found of RouteLLM-style routers with a 7B local weak model on agentic or coding traffic.
- No head-to-head of self-confidence vs self-consistency vs verifier triggers on 7B-8B local models found.

## 3. Planner-worker splits and draft-and-review

### Takeaway
Text-level "local drafts, frontier reviews" often costs more frontier tokens than asking the frontier directly, because it must read the prompt and the draft and may rewrite anyway; it pays when a cheap check removes most calls. Frontier-plans/cheap-executes saves when the executor's reading dominates spend and the executor is competent (mostly 27B+ in the positive results).

### Cited Findings
- AgentCARD (arXiv:2606.20629, 2026-05-28; authors) [FULL-part]: executor reads ~200x more input than the planner emits and costs a median ~6x the planner. Claude-Opus-4.6 planner + Qwen3.5-27B executor: IMO-AnswerBench 80.6% vs 80.2% Claude self-play at ~12x lower cost; MedAgentBench 93.3% at ~2x lower. Qwen3.5-27B planner + GLM-5.1 executor reaches 72.0% on SWEBench-Lite. Self-hosted cost is H100 GPU-hours; no executor 7B-class headline — [AgentCARD](https://arxiv.org/html/2606.20629)
- Claude Code delegation where frontier writes specs and reviews: more expensive than direct (numbers in section 1); reasons given: specs, inspection, recovery, 13 rejected artifacts [FULL] — [Beyond Benchmarks](https://arxiv.org/html/2610.34241)
- Anthropic advisor strategy (2026-04-09; vendor, cloud-to-cloud, not local): small executor consults Opus on demand. SWE-bench Multilingual Sonnet+advisor +2.7 points, -11.9% cost vs Sonnet; BrowseComp Haiku+advisor 41.2% vs 19.7% Haiku alone, 85% cheaper than Sonnet but 29% lower score. Advisor output typically 400-700 tokens. The SWE-bench arms differ in thinking setting and system prompt [FULL] — [Advisor strategy](https://claude.com/blog/the-advisor-strategy)
- Local-Splitter (arXiv:2604.12301, Apr 2026; authors) [FULL]: draft-then-cloud-review changed cloud tokens by -35.0% (edit), -40.5% (explain), -31.1% (RAG) "savings", i.e. increased them; saved 12.6% only on chat. Local Llama-3.2-3B; the "cloud" was a local Gemma-3-4B — [Local-Splitter](https://arxiv.org/html/2604.12301v1)
- Clinical notes (arXiv:2610.19169, 2026-10-13; authors) [ABS]: 4B fine-tuned on-device generator, verifier-triggered escalation: 62 of 250 escalated; 99.6% verified acceptance vs 98.4% frontier-only. Without the loop, acceptance 26.8% (small) vs 74.8% (frontier). Acceptance is judged by the same verifier stack — [Verification routing](https://arxiv.org/abs/2610.19169)
- Same paper, search summary only: frontier generation spend fell $2.50 to $0.73 but verification dominated and the routed system cost 1.74x more in total [SNIP, verify] — [Verification routing](https://arxiv.org/html/2610.19169)
- Planner-executor vs single agent (arXiv:2604.00073, Sonnet 4.6 both, not local): slightly higher success, ~43% more cost [SNIP] — [Terminal Agents Suffice](https://arxiv.org/pdf/2604.00073)
- Asymmetric planner/executor pairings gave no meaningful benefit on offensive-cyber tasks (arXiv:2604.17159) [SNIP] — [Cyber benchmark](https://arxiv.org/pdf/2604.17159)

### Inferences
- Direction, per frontier token: "local reads/explores, frontier decides and writes the final answer" (MinionS, Delegent) has the best evidence. "Local writes, frontier reviews" has the worst, unless review is replaced by tests or another free check. "Frontier gives a short plan or hint, local finishes" (advisor, Shepherding) is promising but shown with stronger or unspecified small models.
- Review cost scales with draft length and source length; it cannot save input tokens, only output tokens, and only if the verdict is mostly "accept".

### Gaps
- No controlled study found that compares both directions (plan-then-local vs draft-then-frontier) on identical tasks with a 7B local model.
- No measured text-level speculative-editing saving with a local drafter and API frontier found (vendor "predicted outputs" style features were not researched).

## 4. Local pre-processing before a frontier call (compression, filtering, sub-question answering)

### Takeaway
Extractive or sub-question pre-reading can cut frontier input several-fold with a 1-2 point loss (8B local) on fact-finding QA; blind token compression has task-dependent losses and, in cached agent loops, can raise the bill.

### Cited Findings
- MinionS-8B loses 0.8-2.2 points per dataset; with 3B models macro accuracy is 6.6-8.6% below remote-only in relative terms (section 1). Summarisation (BooookScore): MinionS ~11.5K prefill tokens vs 108K, rubric 3.01 vs 3.06 for GPT-4o alone and 2.48/2.38 for BM25/embedding RAG (authors) — [Minions](https://arxiv.org/html/2502.15964)
- Local-Splitter local compression alone: cloud savings 22.4% edit, 19.3% explain, -2.6% chat, 18.9% RAG. Route+compress 45/79/57/44%. Judge was a 4B model; 17 of 40 verdict pairs inconsistent; of the consistent ones baseline won 15 vs 5-6 for the treatment, so quality parity is not shown; 10 synthetic samples per workload — [Local-Splitter](https://arxiv.org/html/2604.12301v1)
- LLMLingua family: GSM8K ~1.5 point loss at ~20x, but 13.22 points on BBH at ~7x [SNIP, figures via search summary of the original/notes] — [LLMLingua-2](https://arxiv.org/pdf/2403.12968)
- "Prompt Compression in the Wild" (arXiv:2604.02985, Apr 2026; independent): 30,000+ runs; quality statistically flat on summarisation, code, QA; latency gains up to 18% only beyond ~5k tokens; LLMLingua often misses target ratio [SNIP] — [Compression in the Wild](https://arxiv.org/pdf/2604.02985)
- "Token Reduction Is Not Cost Reduction" (arXiv:2607.12161, Jul 2026, v5 Aug; 2,848 analysed Claude Code runs, 103 tasks, independent of the compression tools) [FULL-part]: cache write 44.3% + cache read 35.4% of billed cost, uncached input 1.3%, output 10.4%; tool outputs ~3.3% of cost. Billed cost change: RTK -2.7%, RTK-ML +6.8% despite 38.4% fewer tool-output tokens, Headroom +48.4%; no detectable success differences (baseline 96%). A separate single-shot study cut cost 59% but applied patches fell from 27/40 to 15/40 — [Token Reduction](https://arxiv.org/html/2607.12161)

### Inferences
- Pre-processing pays when the document is read once, is long, the question is extractive, and relevant material is sparse. It fails economically when the same context would be cached and re-used, or when the compressor rewrites an already-cached prefix.
- Cached-price arithmetic (my estimate, not measured): if cache reads cost 0.05x base input (the ratio in 2610.34241's prices, $0.20 vs $4), a second question over a cached 103K document costs ~5K input-equivalents, below MinionS's ~16K fresh input. MinionS's advantage is then mainly on one-shot queries. Cache writes and expiry change this.

### Gaps
- No study found comparing local-model filtering against frontier-with-prompt-caching on the same long-document benchmark.
- No measured accuracy loss for 7B local extraction specifically.

## 5. Where hybrids lose

### Takeaway
Losses come from spec writing and review by the frontier, rejected local work, short tasks, compression that breaks caches or drops evidence, and latency; sequential planning is where multi-agent splitting degrades most.

### Cited Findings
- Scaling agent systems (arXiv:2512.08296, Dec 2025, v3 Apr 2026; 260 configurations, not local-cloud hybrids): change vs single agent from +80.8% (decomposable finance reasoning) to -70.0% (sequential planning); architectures without central verification propagate errors more [ABS] — [Science of Scaling Agents](https://arxiv.org/abs/2512.08296)
- Delegation roughly doubles latency on short tasks; median DeepSWE task 25 to 38 minutes; ~11% of short tasks cost more; the 2B worker edited source files in 9/50 episodes — [Delegent](https://arxiv.org/html/2611.33098v1)
- Frontier overhead and failed artifacts made delegation up to 8.6x the direct frontier cost per verified success ($1.313 vs $0.153) — [Beyond Benchmarks](https://arxiv.org/html/2610.34241)
- Draft-review and several other tactics increased cloud tokens; the full 7-tactic stack did worse than route+compress on edit and explain — [Local-Splitter](https://arxiv.org/html/2604.12301v1)
- Weak local model in the chat protocol: Minion with Qwen-3B got 0.236 vs 0.630 with Llama-8B, at 3.5x the cost, using ~3-11x more remote input — [Minions](https://arxiv.org/html/2502.15964)
- Laptop-side latency: on an M4 Pro 48 GB with 35B-A3B MoE, a 32k-token document answer took 70-89 s locally vs 2.0-3.7 s cloud; local scored 55/56 on an easy suite vs 56/56 frontier; no hybrid measured (arXiv:2612.39960, 2026-12-23) [FULL] — [Mac study](https://arxiv.org/html/2612.39960)

### Inferences
- The Mac study's hardware and models are well above 16 GB / 7B-8B; expect worse on both latency and accuracy there.
- Under strong sequential dependence there is nothing to parallelise and each handoff forces re-reading; keep such chains in one model and hand the local model only side-effect-free lookups.

### Gaps
- No study found quantifying error amplification from local-to-frontier handoffs specifically.

## 6. How savings should be measured, and weak baselines

### Takeaway
Report billed cost (or subscription quota) per successful task, split into uncached input, cache write, cache read and output, against a frontier-alone arm with caching and a sensible concise prompt; add wall time and local compute. Many published figures omit at least one.

### Cited Findings
- Proposed metric: total billed cost of all runs in an arm / successful runs, failures kept in the numerator (CPS); token reduction correlated weakly with cost (r = 0.15) — [Token Reduction](https://arxiv.org/html/2607.12161)
- Beyond Benchmarks prices uncached, cache read, 5-min and 1-hour cache writes, and output separately; its figures are list-price equivalents, not subscription bills — [Beyond Benchmarks](https://arxiv.org/html/2610.34241)
- Delegent compares against a cached frontier-only baseline, the fairer design; its local electricity/hardware is not priced (API price used for Qwen: 38% of baseline total on DeepSWE) — [Delegent](https://arxiv.org/html/2611.33098v1)
- Minions counts only remote API fees (Jan 2025 GPT-4o prices); the remote-only baseline gets full context; no concise or cached remote-only variant in the parts read (caching is mentioned only regarding conversation history) — [Minions](https://arxiv.org/html/2502.15964)
- Prompt caching alone cut API cost 45-80% over 500+ agent sessions with 10K-token system prompts (arXiv:2601.06007, Jan 2026) [SNIP] — [Don't Break the Cache](https://arxiv.org/html/2601.06007v2)
- Local-Splitter's baseline has no caching, its cloud is simulated, and costs are proxied from a rate card — [Local-Splitter](https://arxiv.org/html/2604.12301v1)
- Developer case study (arXiv:2607.13080): 99.3% cache hit rate cut realised API cost 88.6%; one developer [SNIP] — [Inference Economics](https://arxiv.org/abs/2607.13080)

### Inferences
- Weak-baseline list: Minions (no cached/concise remote-only; accuracy benchmarks with very long one-shot contexts); Local-Splitter (no real frontier, no cache); FrugalGPT/RouteLLM (pre-caching era, single-turn); advisor blog (arms differ in settings).
- For a subscription user, quota weighting of cached vs uncached vs output tokens is what matters and it is not the API price list; savings in API dollars may not translate. It would have to be measured from the usage meter.

### Gaps
- I did not research how any provider's subscription limits weight token classes.
- No published comparison found that includes all of: cached frontier-only baseline, concise-prompt frontier-only baseline, local compute cost, confidence intervals.

## 7. What work from the second half of 2026 added

### Takeaway
The new work is mostly about agent loops: cache-aware accounting, role-based cheap executors, and on-harness delegation tests, with results that range from 33% of baseline cost to several times baseline. Small-model confidence work reinforces that escalation signals are task-dependent.

### Cited Findings
- Cache-aware billed-cost study overturning token-reduction claims (Jul-Aug 2026) — [Token Reduction](https://arxiv.org/html/2607.12161)
- Deferral limits for small models (Aug 2026) — [2608.05064](https://arxiv.org/abs/2608.05064)
- Verifier-triggered escalation with a 4B generator (Oct 2026) — [2610.19169](https://arxiv.org/abs/2610.19169)
- Task- and language-dependent confidence routing (Oct 2026) — [2610.23249](https://arxiv.org/abs/2610.23249)
- Delegation that raised frontier cost (Oct 2026) — [2610.34241](https://arxiv.org/html/2610.34241)
- Delegation that cut it to 33-44% with cached baselines (Nov 2026) — [2611.33098](https://arxiv.org/html/2611.33098v1)
- Local vs cloud on a consumer Mac (Dec 2026) — [2612.39960](https://arxiv.org/html/2612.39960)
- WorkX desktop agent (arXiv:2612.36899): hybrid cut cloud tokens 42.61% and estimated charges 38.05%, mean composite quality 95.53 to 86.44, simulated conversations. The search result showed a stamp of 22 Dec 2026 that the search summary doubted [SNIP] — [WorkX](https://arxiv.org/html/2612.36899v1)

### Inferences
- What would not carry over to a 7B-8B model on a 16 GB laptop: Delegent's Qwen-27B results (needs a workstation GPU; its 2B result is encouraging but coding-only, one group, no intervals, and far weaker with Opus as frontier: 69% of baseline for Opus vs 34% for Sol, across both SLMs as reported); AgentCARD's 27B executors on H100s; IPW coverage with up to 20B-active models and single-turn queries; the Mac study's 35B MoE; the clinical result's fine-tuned 4B with a domain verifier. Closest to carrying over: Minions' 3B/8B long-document extraction numbers, subject to local latency and to comparison against a cached frontier.
- Candidate conditions for a hybrid to pay: (a) long, one-shot or uncached reading with sparse relevant content; (b) subtasks independent and single-step; (c) a free verifier for local output; (d) a task long enough to amortise the delegation prompt; (e) latency not binding.
- Suggested local test (not run): frontier-alone cached and concise vs MinionS-style extraction on the same 30-50 long-document items, scoring quota or billed tokens per correct answer.

### Gaps
- Not covered in depth: the unread tail of Minions, AgentCARD and Token Reduction; code repositories; engineering posts from providers other than those cited.
- No independent replication found for any of the H2-2026 hybrid savings figures.
