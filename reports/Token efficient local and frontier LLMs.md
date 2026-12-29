# Save tokens by sending Claude less

The largest supported saving comes from keeping bulk reading and repeated steps out of Claude's context. Compressing its tool output can raise cost. Shortening its own output saves less, though more in this project than in the published study (see the correction under "Compressing tool output" below). Give mundane work to a script first. Use qwen2.5 7B only where the input is long, the output is short and code can check the result. Let Claude plan, decide and write the final answer. The opposite split, where the local model drafts and Claude reviews, usually costs more. In the best delegation study, about three fifths of the saving came from an instruction telling the frontier model to take fewer steps itself, and only two fifths from the small model. On local reasoning, your own data already show the cheapest gains: one prompt sentence, then a vote of up to five samples, then a consistency filter. For shared state, keep one source of record in files, let scripts pick the page a small model reads, and hold local writes until they are checked. Your `SUMMARY.md` layer has indirect support and the extra `topics/` level has little. Nothing found tests an index on a model as small as yours. Nearly all published savings are in API dollars, and no source says how a Pro subscription weights cached, fresh and output tokens, so measure the effect on your limits yourself.

Evidence labels: **[checked]** means I re-read the number in the paper's own text on 2026-12-28. **[local]** means your measurement: one 7B model on one lookup task. Everything else comes from research notes, mostly made through a summarising fetch tool, from abstracts, or from search snippets **[snippet]**.

## Shorter reasoning is safe only in small doses

Local and Claude tokens are different currencies. A local token costs seconds and a Claude token costs quota, so spending more local tokens to avoid a Claude call can be a good trade.

**Prompts.** "Be concise" cut output 14% on Qwen2.5-3B (301 to 258 tokens) and 24% on Llama-3.2-3B, with accuracy within 1 point. A 100-word limit cut Qwen2.5-3B from 84.4% to 63.8% ([ACL 2025](https://aclanthology.org/2025.findings-acl.1289.pdf)). Chain of Draft, which asks for very terse steps, lost 8 to 27 points on 1.5B to 3B models ([paper](https://arxiv.org/html/2502.18600v2)). Neither was tested on your models.

**Stopping early.** Stopping when the running answer repeats is unsafe: the first three-way repeat was right 50.5% of the time, against 90.7% for finished runs ([paper](https://arxiv.org/pdf/2609.09989)). The same study's confidence-based stop saved 28% of tokens for 0.33 points. It needs a custom decoding loop, and whether ollama allows one is unverified.

**Thinking only when needed.** On GSM8K, Qwen3-1.7B scored 83.0% with thinking off (320 tokens) and 90.7% with it on (2,269). Thinking only when two cheap drafts disagreed gave 89.7% for 1,336 tokens. That trigger fired on 19.7% of questions. On two other small models it fired on 47%, and token use was 90% and 102% of always thinking, so nothing much was saved ([paper](https://arxiv.org/html/2612.35187v1)) **[checked]**. The method also needs a fitted steering vector; two ordinary samples are an untested substitute.

**Your results [local]** agree that sampling beats discussion:

| Setup, `multi_hop` depth 4, 195 tasks | Accuracy | Total tokens per question |
|---|---|---|
| Three agents plus one revision round, bare prompt (001) | 0.61 | 2,564 |
| Vote of 5, bare prompt (001) | 0.61 | 1,385 |
| One sample, step-by-step prompt (001; 0.67 when rerun in 004) | 0.72 | 266 |
| Three agents plus one round, step-by-step prompt (004) | 0.71 | 2,376 |
| Vote of 5, step-by-step prompt (006) | 0.831 | 1,415 |
| Vote of 15, step-by-step prompt (006) | 0.877 | 4,249 |

The consistency filter in 013 added 0.085 to a vote of 3 (0.700 to 0.785) with no extra model calls, but its parser reads only this task. The prompt gain does not transfer to every model: in 005, llama3.1 did not improve. The literature supports the same order. A study at equal total tokens, including a local Qwen2.5-3B, found no agent workflow that detectably beat plain sampling or a single call ([abstract](https://arxiv.org/abs/2612.15580)).

## Mundane work goes to a script first, then a checked 7B

The common claim that small models can handle 40% to 70% of agent calls comes from a position paper. The figures are the authors' estimates and assume models specialised for each task ([paper](https://arxiv.org/html/2506.02153v3)).

| Task | Use | Check or reason |
|---|---|---|
| Renaming, formatting, counting, ID and date extraction | Script, formatter, language server | The rule can be written down |
| Tagging with many past labels | TF-IDF or a small trained classifier | 0.847 against 0.447 for few-shot Qwen2.5-7B on IT tickets ([paper](https://arxiv.org/html/2610.31657)) **[checked]** |
| Tagging with no labels | qwen2.5, if a wrong tag is cheap | Second predictor of a different kind; send disagreements up |
| A few fields from short text to JSON | qwen2.5 with a schema in ollama's `format` field | Each value must appear in the source; compare item counts |
| Logs and test output | Filter with quiet flags and grep; model only annotates | Keep raw lines; never treat "nothing found" as proof |
| Commit messages | Claude if the diff is already in context, otherwise local | Reviewing a draft costs about as much as writing one (inference) |
| Searching notes | Embedding model or keyword search, not a chat model | Spot-check on your own queries |
| Unaided code edits, planning, long agent loops | Claude | Qwen2.5-Coder 14B alone scored 8.9 against 56.0 for DeepSeek-V3 on a code-edit benchmark ([paper](https://arxiv.org/html/2604.19201v1)) |

The ticket comparison is not equal: the classifiers trained on 33,486 labelled tickets and the language models saw 24 examples; TF-IDF was also scored on the full test set and the language models on 1,000 of its tickets. Without labels the classifier is not an option.

**Form is easy to guarantee and content is not.** Constraining output to a schema made it 100% valid on five small models, in a very small test ([paper](https://arxiv.org/pdf/2609.23742)). In a larger benchmark every model, frontier included, got fewer than half of the records fully right ([paper](https://arxiv.org/html/2604.25359v1)). Omissions are the main risk, because sampling again will not reveal an item the model always skips.

**Do not escalate on the model's stated confidence.** On the ticket task, few-shot Qwen2.5-7B's confidence separated right from wrong answers at chance (AUROC 0.509). Agreement among several language-model predictors reached 0.59 to 0.77 ([paper](https://arxiv.org/html/2610.31657)) **[checked]**. Agreement is still weak alone: in your 010, an answer that both peers shared was wrong 14.8% of the time **[local]**. Prefer a check that code can run.

**Models.** Keep qwen2.5. Drop llama3.1 and mistral from this work: they scored 0.22 and 0.18 against 0.51 on your task **[local]**. Qwen3.5-9B is worth a test, not a switch. It runs at 21 tokens/s on your machine **[local]**, but a small independent benchmark on a different Mac put it level with Qwen2.5-7B on basic tool calls and two to four times slower ([benchmark](https://huggingface.co/Manojb/small-llm-tool-use-bench)).

**Plumbing.** Have Claude call a script through Bash that loops over the items, runs the checks and prints a short result. Pointing all of Claude Code at ollama replaces Claude instead of assisting it, Anthropic does not support it ([docs](https://code.claude.com/docs/en/llm-gateway)), and ollama asks for a context of at least 64k ([docs](https://docs.ollama.com/integrations/claude-code)). Your measured ceiling is about 32k **[local]**.

## Claude should decide while the local model reads

**Long documents.** In MinionS, the cloud model writes small questions, a local model answers them over separate chunks, and the cloud model combines the answers. With an 8B local model it kept 97.9% of GPT-4o's accuracy at 18% of the API cost. One row uses your model: on the QASPER paper-question set, **Qwen2.5-7B with GPT-4o scored 0.600 against 0.598 for GPT-4o alone, with 3,440 remote input tokens instead of 54,400**; remote output rose from 90 to 610 ([paper](https://arxiv.org/html/2502.15964)) **[checked]**. That is one dataset, with no interval and no replication found.

Three limits apply:

- **Search may do as well.** In the same paper, keyword search (BM25) passing 50 or more chunks to the cloud model beat giving it the whole document on FinanceBench, and embedding search reached a similar cost and quality to MinionS **[checked]**. Search did poorly on whole-book summaries.
- **Your laptop is slow at reading.** At your measured 230 tokens/s on 4,400-token prompts, one pass over 54,000 tokens takes about 4 minutes.
- **Caching shrinks the gain.** At API prices a cached token costs 0.05 to 0.1 times a fresh one ([docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)), so repeated questions on one document may be cheaper asked directly.

**Coding.** The two closest studies disagree. Both ran on Claude Code and both count API dollars.

| | Delegent ([paper](https://arxiv.org/html/2611.33098v1)) **[checked]** | Beyond Benchmarks ([paper](https://arxiv.org/html/2610.34241)) **[checked]** |
|---|---|---|
| Local model's job | Search, read, run tests, report back | Write code to a specification |
| Who writes the final patch | Frontier model | Local model, then frontier review |
| Frontier cost against working alone | 33% to 53% with GPT-6.1-Sol; **69% with Claude Opus 5.5** | $0.214 and $0.199 against $0.136 per success; second suite $1.313 against $0.153 |
| Tasks solved | Within one task of working alone (GPT-6.1-Sol) | 12/15 and 14/15 against 15/15; 12/45 and 0/45 against 45/45 |
| Local hardware | Dedicated GPU, 131k context | 32 GB M1 Pro, 30B-class models |

The job given to the small model is the clearest difference, though neither study isolates it. Expect the Opus figure at best, because Claude already takes fewer steps than GPT-6.1-Sol. Delegent's 2B model solved none of 30 tasks alone yet worked as a helper, but it made about 106 calls per long task, which would be very slow on your machine.

**You can copy the larger part of Delegent without a local model.** Its instruction says every step re-reads the whole context, so delegate tool-heavy work and keep your own tool use to a few targeted checks. With GPT-6.1-Sol as its own helper, that instruction alone cut cost to 60% and solved 34 of 50 tasks instead of 29 **[checked]**. It has not been tested alone with Claude.

**Compressing tool output is a dead end.** Across 2,848 Claude Code runs, cache writes and reads made up 80% of dollar cost, output 10.4% and tool output about 3.3%. One compressor cut tool-output tokens 38.4% and raised cost 6.8%; another raised it 48.4% ([paper](https://arxiv.org/html/2607.12161)) **[checked]**. In that study's mix, a 24% cut in Claude's own output would save about 2.5% of dollar cost. **Corrected 2026-12-28:** this project's logs have a different mix (942 calls), with output about 32% of list-price cost, cache writes 39% and cache reads 29%, so the same cut would save about 8% **[local]**. Fewer turns and a smaller standing context still cover the larger share. Your limits may weight these differently.

**Split independent items, never one chain.** In 016, one agent scored 0.55 on a 12-step chain, two agents passing exact state 0.44, and four 0.06. The best split used 636 output tokens per right answer against 413. Asked to go 3 levels up, qwen2.5 went too far in 70 of 100 cases **[local]**.

## Shared state should be files that scripts serve

**Keep the record and regenerate the summaries.** Three rounds of compaction kept 36.8% of knowledge, against 90.1% with full context ([abstract](https://arxiv.org/abs/2605.24657)). In another study, facts held only in conversation were missing after 106 of 108 compactions, while facts in a store run by the harness survived all 138 resumes. Agents given a memory store made no voluntary use of it in 114 turns ([abstract](https://arxiv.org/abs/2607.20972)). A script should therefore insert the needed page; do not rely on a 7B to go and find it.

**State constraints word for word.** Summaries keep facts and drop the rules about using them ([abstract](https://arxiv.org/abs/2608.29028)). Your "Do not claim" sections are the right form. A strict schema helps code check records, but a test of over 8,000 workflows found no reliable accuracy gain over prose ([paper](https://arxiv.org/html/2612.04274v1)).

**Hold local writes in a staging file.** Models of 4B to 8B sharing a workspace tended to reuse their own ungrounded notes as evidence ([abstract](https://arxiv.org/abs/2605.31354)). Record the source of each entry and let code or you promote it. Labels alone are not enough: when provenance was only displayed, two of six models still acted on 15% and 67% of planted items, and enforcement in code stopped them unless a user approved one ([abstract](https://arxiv.org/abs/2611.36401)).

**Keep `CLAUDE.md` short.** Human-written instruction files changed success by +2.4 points (p=0.21) and raised cost by up to 19%. They helped every agent tested **except Claude Code**, and repository overviews did not help ([paper](https://arxiv.org/html/2602.11988)) **[checked]**. Yours is 9,461 bytes, roughly 2,400 tokens. Much of it is measured results that belong in on-demand pages.

### The layered index: keep the summaries, test the middle level

**For.** With 20 books, one flat index raised open-question accuracy from 0.257 to 0.462 and halved tokens per question, from 68.3M to 32.5M ([paper](https://arxiv.org/html/2607.17598v1)) **[checked]**. Your longest route (`INDEX.md`, `topics/peers.md`, one summary) is about 5,900 bytes, roughly 1,500 tokens, so it fits a 4,096-token window. Your largest README, at 44,752 bytes, does not.

**Against.** In that study's main tables a second level almost never clearly beat the flat index and was sometimes much worse: 0.640 against 0.913 in one setup, and 0.267 against 0.462 with 20 books **[checked]**. In a separate 709-page wiki study, a capable agent often skipped the index and opened pages directly ([abstract](https://arxiv.org/abs/2607.04576)).

**Why this does not settle your case.** The hierarchy tested loaded every description up front, and the authors blame that for its failures. Yours loads each level on demand. The appendix also has cells where the hierarchy beat the flat index with a weaker harness (0.330 against 0.137, and 0.310 against 0.221), so "never better" is too strong **[checked]**. The smallest open model tested had 27B parameters. **Nothing found tested a 7B model or a 4,096-token window.**

**My reading.** The summaries do the useful work. All 17 topic entries total about 6,600 characters without duplicates, roughly 1,650 tokens, so one flat page would fit beside a summary. The `topics/` level now costs an extra step and saves little. It earns its place only when the flat page outgrows the window.

## What to try first

Three changes need no test: script whatever has a written rule, stop considering output compressors, and move results out of `CLAUDE.md`. The rest are ranked by value per unit of effort. Tests 1 and 2 make no model calls; run the local ones after 017 finishes. Thresholds are my proposals.

1. **Stop voting once the leader cannot be caught.** Replay the stored samples from 004 and 006 in order, with a planned vote of 5. The answer matches the full vote by construction, so only the saving is unknown. *Success:* identical answers on 195 of 195 tasks and a mean of 4.0 samples or fewer (20% saved).
2. **Accept locally when three samples agree, otherwise escalate.** Replay the same traces. *Success:* accepted answers at least 95% right, covering at least 40% of tasks. I expect a fail on accuracy, given the 14.8% error in 010. If it fails, require a code check as well.
3. **Give Claude the "fewest own steps" instruction.** Run 8 to 10 paired, read-heavy tasks with and without it. Record turns, the four token classes from the session logs, and the change in your usage meter. *Success:* no fewer tasks passed and at least 20% less usage. This is a screen; n is too small to prove equal quality. It also gives you the missing link between tokens and limits.
4. **Compare index layouts on qwen2.5 at `num_ctx` 4096.** Use 40 questions with exact answers and three arms: flat page, current layers, and a script that inserts the right summary. *Success for the layers:* a paired 95% interval above zero against flat. Otherwise merge `topics/` into one page. If the inserted page wins by 0.10 or more, make scripts choose pages. Forty questions will detect only large differences.
5. **Extract fields from 50 of your own files.** Use a schema, a source-substring check and a count check. *Success:* at least 95% of fields right, every wrong one flagged, and fewer Claude tokens than doing it directly, including review and redo.
6. **Read long documents three ways.** Take 20 one-off questions and compare Claude alone, keyword search then Claude, and qwen2.5 over chunks then Claude. *Success for the local model:* no more than one extra error against Claude alone, at least three times fewer Claude input tokens, and better than keyword search on one of the two. If search ties, use search.

## What I re-checked

I re-read eight papers as raw text. Every number I looked up matched the notes, but five papers held details that change the advice.

| Paper | Added or changed |
|---|---|
| Minions | The notes said no 7B accuracy was reported. There is one row, and it is qwen2.5. Search was also competitive. |
| Delegent | Three fifths of the saving came from the instruction. |
| Progressive disclosure | The hierarchy wins some appendix cells, and it loaded all descriptions up front. |
| Instruction files | Claude Code was the one agent that human-written files did not help. |
| Token Reduction | The one compressor with a small saving (2.7%) did not hold up on held-out tasks. |
| Beyond Benchmarks | Matched. Counting 16 sessions cut off by a usage limit as failures gives 37/45 against 8/45; the direction holds. |
| Ticket routing; draft-disagreement routing | Matched. |

I did not re-check the other sources. The concise-prompt and early-stopping figures were read in the paper text by the researcher, not by me. Figures marked "abstract" were never checked against a full paper. Most 2026 items are unreviewed preprints, and I found no independent replication of any hybrid saving. I left out one energy preprint because its power figures are implausible.

## Conclusion

The useful question about each piece of work is whether Claude needs to see it at all. If a script can do it, model choice does not matter. If code can check it, a 7B is probably good enough. If only Claude can check it, delegation has already lost most of its value.

That makes checkers a better investment than more local models. Your 013 filter is an example: a small parser improved a vote without a single extra token. The main unknown is how your subscription counts tokens, and test 3 is the cheapest way to find out.
