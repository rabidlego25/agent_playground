# Shared state between a frontier model and short-context local models

Compiled 2026-12-28. Read-depth labels used on every finding:
- **[page]** page fetched; it was read through a fetch tool that returns a small model's summary of the page, not the raw text. Verify exact numbers before publishing them. "partial" means the fetch truncated.
- **[abstract]** abstract page only, same summariser.
- **[snippet]** search-result text only. Treat as unverified.

Each finding is also marked **measured** or **opinion/design** where it is not obvious. Most 2026 arXiv items are unreviewed preprints.

## 1. What designs exist, and what has been measured for each?

### Takeaway
Designs in the literature: repo instruction/memory files, blackboards, governed/provenance memory stores, vector and graph memory, summarised handoffs, references/artifact stores, KV-cache sharing. Measurements are mostly of single designs on their own benchmarks; no comparison across designs with token cost held on one axis was found.

### Cited Findings
**Files and filesystems**
- Vendor-measured: a plain filesystem agent (GPT-4o mini) scored 74.0% on LoCoMo vs 68.5% reported for Mem0's graph variant; the Mem0 comparison is contested because the other side's method was not reproducible (2025-08-12) [snippet] — [Letta](https://letta.com/blog/benchmarking-ai-agent-memory)
- A 2026 preprint reports a harness that self-manages flat text files via tool calls has the best cross-task ranking among memory systems [snippet] — [arXiv:2606.04315](https://arxiv.org/html/2606.04315v1)

**Blackboard**
- Measured: blackboard multi-agent system for data-lake discovery, 13-57% relative gain in end-to-end task success and up to 9% relative F1 gain over best baseline; abstract reports no token cost (v1 2025-09-30, v2 2026-01-31) [abstract] — [arXiv:2510.01285](https://arxiv.org/abs/2510.01285)
- LbMAS (2025-07) reports second-lowest token use on MATH while performing well [snippet] — [arXiv:2507.01701](https://arxiv.org/pdf/2507.01701)
- PatchBoard (shared structured state, 2026) reports 45.5k tokens per successful task vs 368.3k LangGraph and 64.2k Flock [snippet] — [arXiv:2605.29313](https://arxiv.org/pdf/2605.29313v1)

**Vector stores and knowledge graphs**
- Opinion/practitioner: grep degrades on paraphrase and synonyms, favouring vector search as a store grows; temporal graphs help relational queries but each write fans out into several LLM calls; concurrent file writes can corrupt data [snippet] — [Oracle developer blog](https://blogs.oracle.com/developers/comparing-file-systems-and-databases-for-effective-ai-agent-memory-management)
- No benchmark found reporting tokens per query and per write for file vs vector vs graph (see Gaps).

**References instead of content**
- Vendor engineering report (2025-06-13): subagents write outputs to external storage and pass lightweight references to the coordinator, to avoid "game of telephone" loss and copying large outputs through history. No separate measurement of the effect is given [page] — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Counter-signal: an "artifact-only" communication strategy used about 3x the tokens because it needed more turns [snippet] — [arXiv:2606.05304](https://arxiv.org/pdf/2606.05304)

**Frontier/local delegation (state stays local, only subtask results travel)**
- Measured (ICML 2025; submitted 2025-02-21): naive local-remote chat cut remote cost about 30x but recovered about 87% of frontier performance; MinionS (frontier decomposes, local model processes short chunks in parallel) cut cost about 5.7x at about 97.9% of performance. Authors attribute the naive loss to the local model's difficulty with multi-step instructions and long context [abstract] — [arXiv:2502.15964](https://arxiv.org/abs/2502.15964)
- MinionS with an 8B local model: 97.9% of remote-only performance at 18.0% of cloud cost; with 3B: 93.4% at 16.6% [snippet] — [arXiv:2502.15964 HTML](https://arxiv.org/html/2502.15964v1)

**KV-cache sharing (only when you control the serving stack)**
- KVComm reports over 70% KV reuse across multi-agent workloads [snippet] — [arXiv:2510.12872](https://arxiv.org/html/2510.12872v2)

### Inferences
- "Local model reads the long thing, frontier gets a short result" (MinionS) has the clearest measured cost/quality trade-off found for unequal models. It was measured on long-document QA, not on persistent project state.
- KV-cache sharing does not apply to a hosted frontier model paired with a local one; the two cannot share a cache.

### Gaps
- No measured study of structured task queues as shared state for unequal models.
- A June 2026 preprint "Reference, Summary, or KV Cache?" (protocol TOAP) surfaced once in a search summary, reportedly finding reference-passing is no token win over good prompting, only lossless re-expansion. No URL or arXiv ID could be confirmed; do not cite.
- No head-to-head of file, vector, graph and blackboard with tokens and accuracy on the same tasks.

## 2. Information loss: free text, repeated summarising, structured records

### Takeaway
Summarising loses information, especially qualifiers, constraints and anything not needed by the current question, and tighter budgets and repeated passes make it worse. A schema does not reliably fix this: preregistered tests found structured-vs-summary effects that change sign with the task set.

### Cited Findings
- Measured (2026-08-29, GPT-5-mini and DeepSeek-R1-32B): summaries keep operational facts but drop "boundary metadata" (how facts may be used). Uncompressed free text kept about 80% of boundary markers; a 25-word budget about 57%, with operational facts near ceiling. Vague boundary wording leaked in 73% (GPT) and 50% (DeepSeek); explicit constraints under 15% [abstract] — [arXiv:2608.29028](https://arxiv.org/abs/2608.29028)
- Same paper, a table reportedly shows marker survival 0.73 under structured schema vs 0.28 under compressed free text [snippet] — [arXiv:2608.29028 HTML](https://arxiv.org/html/2608.29028v1)
- Measured, preregistered (2026-12-02; over 8,000 workflows, nine models, exact scoring): "No interface effect held up across task sets." Structured minus summary: +17.0 points (confounded: the Qwen3 "summaries" were bare JSON; Llama alone +6.2 n.s.), then -7.6 with genuine summaries (p=0.009), then +11.5 and +21.5 on new root sets; pooled v5-v7 +6.5 n.s. with I²=87% (Qwen3-8B, 108 roots). Four of five newer models were equivalent within ±10 points (GLM-4.7-Flash not established) [page, partial] — [arXiv:2612.04274](https://arxiv.org/html/2612.04274v1)
- A typed JSON schema did not reliably beat free text at keeping constraints intact; summarisation loss and in-transit tampering need different fixes (2026) [snippet] — [arXiv:2611.07483](https://arxiv.org/html/2611.07483v1)
- Measured (2026-12-10): query-aware summaries do better on the immediate question but worse on held-out later questions; larger word budgets do not close the gap; extractive sentence selection narrows it only by lowering overall performance [abstract] — [arXiv:2612.16320](https://arxiv.org/abs/2612.16320)
- Measured (2026-05-23): across ten software-development conversations (1,146 questions), three cascading compaction cycles retained 36.8 ± 3.0% of knowledge (no-context floor 11.8%, full-context ceiling 90.1%). Base model not named on the abstract page. The paper's proposed fix is nightly LoRA consolidation (80.4%) [abstract] — [arXiv:2605.24657](https://arxiv.org/abs/2605.24657)
- Measured (2026-07-23, one coding task; n and models not on abstract page): ten facts held only in conversation vanished at the first summary and stayed absent in 106 of 108 compactions; the same facts in a harness-owned store arrived intact through 138 compact-resumes. Agents made 0 voluntary memory operations across 114 turns even with a pre-seeded store; 39% of re-reads within a session re-bought content [abstract] — [arXiv:2607.20972](https://arxiv.org/abs/2607.20972)
- Theory, not measurement: lossy compaction is irreversible and errors should grow super-linearly with the number of passes [snippet] — [arXiv:2607.08032](https://arxiv.org/pdf/2607.08032)

### Inferences
- Keep the source record and treat summaries as regenerable views with a pointer back. This follows from the held-out gap and compaction results; no paper tested exactly this against alternatives with unequal models.
- Constraints ("do not reuse seeds X", "pre-fix data not comparable") are the kind of content most at risk in compression; they are better as verbatim explicit statements than as summary prose.
- A schema is worth it for machine checking (required fields, provenance, expiry), not as a demonstrated accuracy gain.

### Gaps
- No study found measuring loss over N repeated file-level rewrites by an LLM (summary of a summary on disk) with a small local reader.

## 3. Layout for 4k-32k windows; do instruction files help?

### Takeaway
One routing level (a flat index to chunks) has some measured support once a corpus outgrows what an agent can search itself; deeper hierarchies were no better and sometimes much worse. Nothing found tests a 4k-window or 7B model. Instruction files measurably change behaviour and cost, with small or mixed effects on success.

### Cited Findings
**Progressive disclosure**
- Measured (2026-07-20; gpt-5.4-mini, claude-haiku-4.5, open-weight qwen3.6-27b; InfiniteBench; 3 seeds) [page] — [arXiv:2607.17598](https://arxiv.org/html/2607.17598v1):
  - Single book, Claude-Code/haiku-4.5 En.MC: raw 0.745, flat 0.867, hierarchical 0.869. Codex/gpt-5.4-mini: no gain (raw 0.894, flat 0.898, hier 0.887). Pi/gpt-5.4-mini: flat 0.913 vs hierarchical 0.640.
  - 20 books, En.QA (Codex): raw 0.257, flat 0.462, hierarchical 0.267; tokens per question about 68.3M raw vs 32.5M flat (uncached upper bound).
  - Conclusion: one routing level is enough; disclosure "buys context, not intelligence". Limits: memorisation confound on En.MC, one benchmark family, gains absent or negative on Chinese.
- Measured, preregistered ablation on a 709-page LLM-maintained markdown wiki (v1 2026-07-06, v2 2026-10-07): a capable agent often skipped the index and opened the target page directly, so expected savings largely did not appear; cost still fell in every condition and answer quality stayed within margin, but quality was not shown to hold when the agent was forced to load the catalog first. Judge was mainly a model [abstract] — [arXiv:2607.04576](https://arxiv.org/abs/2607.04576)
- Vendor observation: agents check the memory directory and read files on demand ("just-in-time"); the Claude memory tool truncates text views over 16,000 characters. Design guidance, no measurements [page] — [Claude memory tool docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)

**Instruction files (AGENTS.md / CLAUDE.md)**
- Measured (ETH; submitted 2026-02-12, v3 stamped 2026-09-29) [page, partial] — [arXiv:2602.11988](https://arxiv.org/html/2602.11988):
  - LLM-generated files: resolution about -0.5 points (SWE-bench) and -2 (138-task AGENTbench/CTXbench), not significant; cost about +20% and +23%.
  - Developer-written: about +2.4 points, p=0.21, not significant; cost up to +19%. Developer beat LLM-generated by about 7 points (p=0.038 on CTXbench).
  - With all other docs removed, LLM-generated files helped by about 2.7 points.
  - Agents: Claude Code (Sonnet 4.5), Codex (GPT-5.2, GPT-5.1 mini), Qwen Code (Qwen3-30B-coder). Python only.
  - Note: search summaries of an earlier version quote +4% / -3%; use the v3 figures.
- Measured (Jan 2026, v2 Mar 2026; 124 small PRs, 10 repos, Codex gpt-5.2-codex only): with AGENTS.md, median wall-clock -28.64% and median output tokens -16.58% (both p<0.05); median total tokens +1.29% and median input +3.41% (not significant). Correctness was not evaluated [page] — [arXiv:2601.20404](https://arxiv.org/html/2601.20404v2)
- A 2026 paper on stale instruction files overriding the code in coding agents exists; only its title was seen [snippet] — [arXiv:2610.30571](https://arxiv.org/pdf/2610.30571)

### Inferences
- The two AGENTS.md studies are not strictly contradictory: one measured success and cost on issue resolution, the other time and output tokens without correctness.
- Evidence supports: short, human-written, non-redundant instruction files; a single flat index with one-line descriptions; pages reachable by guessable paths. It does not support adding more levels.
- For a 4k-window reader, the harness should probably select and inject pages rather than rely on the model to navigate an index (2607.20972 and 2607.04576 both show agents not using stores/indexes as designed; MinionS has the frontier model do the chunking). Untested for this case.
- A four-level chain (index, topic, summary, README) costs a tool call plus carried context per level; in a 4,096-token window that is material. This is arithmetic reasoning, not a measurement.

### Gaps
- No study found of context files or hierarchical indexes with 7B-14B models or 4k windows. Any claim that layered indexes help small local models is currently opinion.
- "Is Progressive Disclosure..." tested no model smaller than 27B open-weight.

## 4. Frontier prompt caching and state layout

### Takeaway
All three vendors cache exact prefixes, so put stable state first, append rather than edit, and treat any edit or compaction of early context as a one-off re-write of everything after it.

### Cited Findings
**Anthropic** (page undated; accessed 2026-12-28; [page, partial: first 100k of 168k characters]) — [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- Prefix order is tools, then system, then messages; a change invalidates that level and all after it; matching is exact.
- TTL 5 minutes default (refreshed free on hit, measured from request start); 1 hour optional.
- Price relative to base input: 5-min write 1.25x, 1-h write 2x, read 0.1x in general, 0.05x for Opus 5.5/5.6 and Sonnet 5.5/5.6, 0.025x for Fable/Mythos 5.1 and 5.2.
- Minimum cacheable prefix: 512 tokens (Opus 5/5.5/5.6, Sonnet 5.5/5.6, Haiku 5.5, Fable); 1,024 (Sonnet 5, Sonnet 4.6, Opus 4.8); 4,096 (Haiku 4.5, Opus 4.5/4.6).
- Up to 4 breakpoints; lookback at most 20 block positions.
- To change instructions mid-conversation, append a system message rather than editing the top-level system prompt.

**Anthropic context editing** (beta `context-management-2025-06-27`; accessed 2026-12-28) [page, partial] — [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing)
- `clear_tool_uses_20250919` defaults: trigger 100,000 input tokens, keep last 3 tool uses. Clearing invalidates the cached prefix; use `clear_at_least` to make it worth the re-write. On Opus 5.6 and Sonnet 5.6 the API sends no warning to save information before clearing. No measured results on the page.

**OpenAI** (page undated; accessed 2026-12-28) [page] — [Prompt caching guide](https://developers.openai.com/api/docs/guides/prompt-caching)
- "Cache reuse requires the entire rendered prefix to match." Minimum 1,024 tokens for GPT-5.6+.
- GPT-5.6+: 30-minute default lifetime at 1.25x write; 12h at 2.5x; reads 0.1x (0.05x for some models).
- Advice: append rather than rewrite; keep tool definitions and order stable; compaction changes the prefix, so the next request may reuse less.

**Google** (no last-updated date; accessed 2026-12-28; fetched from aistudio.google.com after a 301 from ai.google.dev) [page] — [Gemini caching](https://aistudio.google.com/docs/caching)
- Implicit caching default on 2.5+; minimum 4,096 tokens (Gemini 3 and 4), 2,048 (2.5); discount 95% (Gemini 4), 90% (several 3.x); best-effort retention up to 24 h.
- Announced for 2027-01-12: Gemini 4 cache writes billed 1.25x with a default 5-minute minimum TTL.

### Inferences
- On Sonnet/Opus 5.6 a re-written token (1.25x) costs 25 times a cache-read token (0.05x). Editing a file block that sits early in the context is far more expensive than appending a correction; editing the file on disk costs nothing until it is re-read or re-loaded at a session start.
- Layout that follows: stable instructions and index first, volatile state (status, latest results, timestamps) last or fetched by tool call; batch compaction rather than clearing often.
- Append-only logs suit caching but grow past a 4k-window reader; a log plus a regenerated current-state view serves both.

### Gaps
- How Claude Code itself places breakpoints and when it re-reads project files was not researched.
- Prefix-cache behaviour of local runtimes was not researched (no local runs allowed).

## 5. Who may write; pollution, poisoning, expiry

### Takeaway
Writing to persistent shared state is the main risk surface: poisoned or wrong entries persist and get reused. Runtime-enforced provenance has the best measured result found, at a utility cost; small models reusing their own ungrounded notes amplify errors.

### Cited Findings
**Small models polluting shared state**
- Measured (2026-05-29, 4B-8B visual agents, document QA): naive shared workspaces tended to amplify hallucinations; failure modes "noise reinforcement" (ungrounded notes reused as evidence) and "policy collapse" (extra context pushes to vague short answers); without explicit verification, more compute could correlate negatively with performance. Single author [abstract] — [arXiv:2605.31354](https://arxiv.org/abs/2605.31354)
- ACL 2026: agents replicate and amplify errors from retrieved memory records ("experience-following") [snippet] — [ACL 2026 long 27](https://aclanthology.org/2026.acl-long.27.pdf)
- Master's thesis (2026-06): contaminated entries reused at rate 0.589, step-level error about 3.95x the no-memory baseline; not peer reviewed [snippet] — [Helsinki thesis](https://helda.helsinki.fi/server/api/core/bitstreams/54b67473-28d9-43d4-a75c-14bc3dab822e/content)

**Attacks**
- Six attack classes over four memory write channels (MPBench); more aggressive write/retrieve is more exploitable; prompt-injection defences do not cover memory poisoning (v1 2026-06-03) [abstract] — [arXiv:2606.04329](https://arxiv.org/abs/2606.04329). An average attack success of 50.46% was quoted in search text but not on the abstract page [snippet].
- Sleeper poisoning via external documents/web/repositories: poisoned memories written in up to 99.8% (GPT-5.5) and 95% (Kimi-K2.6) of cases; once retrieved, attacker-intended actions in 60-89% (v2 2026-05-18). No small models on the abstract page [abstract] — [arXiv:2605.15338](https://arxiv.org/abs/2605.15338)
- Attacks on memory shared across users via injection (AMIA), Findings of EMNLP 2026 [snippet] — [paper](https://aclanthology.org/2026.findings-emnlp.1312.pdf)

**Defences**
- Measured (2026-11-26; six models, unnamed; 60-session synthetic workload, 150 planted items per model): no defence, planted items caused a wrong action in 2-93% of cases; provenance labels shown only, 0-1% on four models but 15% and 67% on two; runtime enforcement, none succeeded unless a simulated user approved a bad confirmation. Cost: correct completion without asking the user fell to 86% (3-14 points). Unenforced labels cost label-respecting models up to 30 points. Attacks were non-adaptive; single author [abstract] — [arXiv:2611.36401](https://arxiv.org/abs/2611.36401)
- Provenance-based defences that block most attacks also discard the most legitimate memory [snippet] — [arXiv:2610.22959](https://arxiv.org/pdf/2610.22959)
- Survey proposes five primitives: write authorisation, provenance visibility, scoped retrieval, rollback, verified forgetting; defences only at retrieval/execution time are insufficient (design opinion) [snippet] — [arXiv:2604.16548](https://arxiv.org/html/2604.16548v2)
- Vendor guidance for the Claude memory tool: validate paths, strip sensitive data before write, cap file size, expire files not accessed for long; Claude "usually" refuses to write sensitive data (no rate given) [page] — [memory tool docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)

### Inferences
- Supported direction: local models propose (append to a staging area with provenance); a checker (deterministic test, frontier model or human) promotes. Enforcement must be in code, since labels alone failed on some models.
- "Frontier-approved writes" has no direct measurement; the measured defence is runtime provenance enforcement, not model review. A frontier reviewer is itself susceptible (GPT-5.5 figure above).
- A git repository already gives versioning, authorship and rollback; it does not give expiry or verification that a fact is still true.

### Gaps
- No measured comparison of single-writer vs multi-writer vs reviewed-writer for unequal models.
- No measured study of TTL/expiry policies for stale facts was found.

## 6. Duplicated tokens and synchronisation overhead

### Takeaway
Multi-agent systems spend much of their tokens on repeated shared context; the headline figures are vendor or preprint numbers and one is a model, not a measurement.

### Cited Findings
- Measured, vendor (2025-06-13): agents use about 4x the tokens of chat, multi-agent about 15x; token use alone explained 80% of performance variance on BrowseComp [page] — [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)
- Modelled, not measured (2026-03, single author): 5 agents x 50 steps x 8,192-token shared document is about 2M tokens under naive broadcast; proposes cache-coherence-style invalidation, verified formally, not benchmarked. It cites 86% (flat) and 72% (linear) duplication from another study [snippet] — [arXiv:2603.15183](https://arxiv.org/pdf/2603.15183)
- Measured (2026-04): 91-97% pairwise KV block similarity across an 8-agent round (serving memory, not billed tokens) [snippet] — [arXiv:2604.03143](https://arxiv.org/pdf/2604.03143.pdf)
- 29-38% of tokens in five-agent code-review pipelines said to be redundant; method not shown [snippet] — [arXiv:2604.17400](https://arxiv.org/html/2604.17400)

### Inferences
- Pull (read by reference when needed) rather than push (broadcast full state) is the common recommendation; the saving depends on the reader not needing extra turns to find things (see 2606.05304 in section 1).

### Gaps
- No measurement of synchronisation overhead (stale reads, conflicts, re-reads after change) for frontier plus local pairs.

## 7. Privacy

### Takeaway
Keeping the task local is the only strong protection; redaction handles explicit identifiers reasonably but fails for code and for identity implied by content.

### Cited Findings
- Measured (arXiv v1 2026-04-13, HTML header 2026-08-24; 1,300 synthetic prompts) [page] — [LLM-Redactor, arXiv:2604.12064](https://arxiv.org/html/2604.12064v1):
  - Best practical combination (local routing + redaction + rephrasing): combined leak 0.6% on PII prose, 6.4% on secrets, 31.3% on proprietary code, 43.6% on implicit identity.
  - NER redaction alone: 15.3% (PII), 58.5% (code). Local routing alone: 6.3% (PII), 59.9% (code); only 38% of code requests could be answered locally.
  - Judged semantically, implicit identity leaked at least 95% under every configuration.
  - Judge preferred the unredacted response about 75-80% of the time (n=50, local 4B judge). B adds under 50 ms; rephrasing adds 1-2 s.
- Explicit audience/constraint statements and especially an audience allowlist reduced leakage in summarised handoffs; prompt-only fixes and exact-string redaction helped only partly [abstract] — [arXiv:2608.29028](https://arxiv.org/abs/2608.29028)
- PAPILLON (2024-10) introduced local-proxy "privacy-conscious delegation" with leakage and quality metrics [snippet] — [arXiv:2410.17127](https://arxiv.org/pdf/2410.17127)
- Newer methods claim better trade-offs than placeholder redaction (contextual-integrity rewriting; surrogate values) [snippet] — [arXiv:2606.04067](https://arxiv.org/pdf/2606.04067), [arXiv:2606.29567](https://arxiv.org/pdf/2606.29567)

### Inferences
- Classify at write time (local-only vs shareable, as a path or field) instead of relying on redaction at send time. A frontier coding agent with repository access can read anything in the tree, so local-only content must be outside what it can access.
- MinionS-style delegation reduces tokens sent but was evaluated for cost, not privacy; local outputs returned to the cloud can carry the sensitive content.

### Gaps
- No evaluation of redaction or delegation for agentic coding sessions with tool access.

## Cross-cutting: supported choices and open choices

### Takeaway
(Synthesis for the report writer; all inference from the findings above.)

### Cited Findings
- None new; see sections 1-7.

### Inferences
Supported by at least some measurement:
1. One source of record on disk; summaries are derived, regenerable, and point back (held-out gap, compaction loss).
2. Constraints stated verbatim and explicitly, not compressed (2608.29028).
3. One routing level; do not deepen hierarchies (2607.17598).
4. Harness delivers required facts; do not rely on the model choosing to consult memory (2607.20972; 2607.04576).
5. Keep instruction files short and human-written (2602.11988).
6. Stable content first, append corrections, compact rarely (vendor rules).
7. Small-model writes are quarantined until checked; provenance enforced by code (2605.31354, 2611.36401).
8. Delegate chunked reading to the local model with frontier decomposition when cost matters (2502.15964).
9. Keep sensitive content where the frontier agent cannot read it (2604.12064).

Open:
- Whether any layout helps 7B models at 4k (unmeasured; directly testable: same questions, raw vs flat index vs layered vs harness-injected page, paired tasks, with tokens).
- Schema records vs prose for unequal readers.
- File vs vector vs graph at equal token budget.
- Who approves writes (frontier, tests, human) and how stale facts expire.
- How much repeated LLM rewriting of summary files drifts.

### Gaps
- Sources are weighted toward 2026 preprints, many single-author; few were read beyond the abstract. Nothing here was replicated locally.
