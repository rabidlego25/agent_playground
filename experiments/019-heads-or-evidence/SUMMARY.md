# 019: Does the decider count heads or evidence?

Topics: peers
Status: complete, 2026-12-29
Question: Does a deciding agent follow eight colleagues over one, and does it still do so when told the eight share one source?
Answer: It depends on the model. mistral 7B and qwen2.5 14B follow eight strongly, even when wrong; qwen2.5 7B, the main test, was not clearly swayed. mistral mostly takes the group's word; 14B traces the route itself, then repeats the group's miscount.

## Key numbers
- Pull = accuracy when the eight are right minus when they are wrong. qwen2.5 7B: +0.135 [-0.021, +0.292], not confirmed; about 0.5 was expected.
- Others: mistral +0.865, qwen2.5 14B +0.573, 1.5B +0.438, 3B +0.198, llama3.1 +0.167. Pull did not fall with size.
- qwen2.5 14B: 0.69 alone, 0.84 against three wrong reports, 0.42 against eight. On puzzles it solved alone twice: 0.91 and 0.40.
- All 54 of its replies giving the group's wrong name had the true route written out; 13 mention the reports.
- Told of "one source", pull fell only in part: mistral 0.865 to 0.677, 14B 0.510 to 0.385.

## Do not claim
- That qwen2.5 7B ignores groups (up to about 0.29 is not ruled out) or trusts copies more (the plan bars reading that).
- That weak or small models are the ones swayed.
- That 14B defers to a majority. It may copy a repeated mistake. Found post hoc, not yet confirmed.
- That a small shift means weighing evidence. An irrelevant sentence moved pull about as much.
- Anything about real copying. The "one source" claim was untrue.

## Setup
- 96 puzzles, 14 calls each per model, six 4-bit models, reports written by qwen2.5 7B.

## More detail
- `README.md`; `post_hoc.py` for checks added after the plan
- `do-ai-models-follow-the-crowd-2026-12-29.pdf`: plain-language version
