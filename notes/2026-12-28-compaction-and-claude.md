# What compaction does to Claude (literature, 2026-12-28)

Compaction replaces older conversation with a summary. Published evidence says it reliably loses
details, but often does not lower benchmark scores. No clean test was found of the same Claude model
on the same tasks with and without it.

Read through web-fetch agents, partly as summaries. Mostly unreviewed preprints and posts. Check a
number at its source before relying on it.

## Task performance

- **Opus 4.6, OpenCode:** scores changed little whether it compacted at 160K or 380K tokens. Two runs
  per setup on a handful of tasks ([2610.31778](https://arxiv.org/html/2610.31778)).
- **Sonnet 5.5 and Haiku 5.5, custom harness:** no steady decline over repeated compactions. Against a
  fresh session per task, Sonnet ranged from slightly worse to much better and Haiku averaged worse on
  all three benchmarks. That comparison also changes what the model remembers, so it does not isolate
  compaction ([2612.10884](https://arxiv.org/html/2612.10884)).

## What is lost

- **Real Claude Code sessions:** compacted context held 6% of exact answers and 40% of gist answers.
  Agents with only that context scored 22-35% on details; Claude Code with its normal tools scored 85%.
  The author sells a recall tool ([2611.39334](https://arxiv.org/html/2611.39334)).
- **Opus 5.5 replay, seven sessions:** right answers 24/27 before compaction, 33/49 after one, 8/40
  after two, 0/29 after three. Reasons behind rules, exact tool output and Claude's own earlier
  statements were among the losses. Company blog
  ([Trail](https://trailhq.com/blog/claude-code-compact)).
- **Sonnet 5.5 auto-compact:** 24 of 108 facts recalled in the longest chats, against 104 with a
  plugin's handoff. The plugin author's own test, three chats per condition, context sizes not matched
  ([issue 114703](https://github.com/anthropics/claude-code/issues/114703)).
- **Sonnet 4.6, not Claude Code:** rule violations rose from 0% to 19%. Re-inserting the rules brought
  them back to 0%. 27 runs per condition ([2606.22528](https://arxiv.org/html/2606.22528v2)).

## What Anthropic has published

- No before-and-after test of `/compact` was found.
- The 39% improvement often quoted comes from clearing old tool results plus a memory tool, not from
  summarising ([post](https://claude.com/blog/context-management)).
- The docs say quality also degrades as a conversation grows, so never compacting has a cost too
  ([docs](https://platform.claude.com/docs/en/build-with-claude/compaction)).

## For this repo

- Keep exact numbers, commands and standing rules in files.
- Compact at natural breaks. Prefer a fresh session from a written handoff to a second or third
  compaction. This is an inference from the results above, not a tested rule.
- The open test is `/compact` against a written handoff on our own sessions.
