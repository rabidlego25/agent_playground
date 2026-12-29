# Start here

A lab for testing how AI agents perform. Read only what your question needs:

1. This page.
2. One topic page: every experiment on that topic, with its answer.
3. One `SUMMARY.md`: key numbers, and claims that are wrong or unproven.
4. The full `README.md`, only for methods or exact tables. Some are over 40 KB.

## Topics

| Your question is about | Read |
|---|---|
| Agents reading each other's answers, panels, swarms | `topics/peers.md` |
| Asking one model several times, voting, prompts | `topics/sampling.md` |
| Splitting work, handoffs, notes, roles | `topics/splitting.md` |
| Context window, repeat penalty, ollama settings | `topics/runtime.md` |
| Sandboxes, prompt injection, safe scoring | `topics/safety.md` |
| How to run or change an experiment | `notes/how-to-run.md` |
| What to try next | `notes/open-questions.md` (long) |

If you know the experiment number, go straight to `experiments/NNN-name/SUMMARY.md`.

## Rules for using results

- Quote numbers from `SUMMARY.md`. Older READMEs and notes still contain corrected or
  retracted numbers, kept for the record.
- Check "Do not claim" before stating a finding.
- Almost every result is one small model (qwen2.5 7B) on one task (`multi_hop`: follow a chain of
  "X reports to Y" facts). Say so when you quote one.
- If a page does not answer the question, say so. Do not guess.
