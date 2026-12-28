# 007: Do specialised roles beat one agent on code repair?

Topics: splitting
Status: parked, 2026-09-11; comparison never run
Question: Does routing work between specialised agents beat one well-prompted agent on a tool-using task?
Answer: Unknown. The multi-agent add-on ran as a single agent with 0 messages between agents, so there was nothing to compare. A single agent already repairs 0.88 of the defects.

## Key numbers
- Single agent: 50 of 57 repaired across five screens.
- Four apparent difficulty changes between screens were noise at n=20.

## Do not claim
- That roles help or hurt.
- That defects needing more edits are harder: they were easier (9 of 9, against 6 of 11).

## Setup
- OpenClaw 2026.9.3 with gemini-3.5-flash-lite on a free tier; task world in `lib/worlds/repair.py`.
- A harder task ladder is built and pre-registered but not run (needs about 900 requests).

## More detail
- `README.md`
- `ARM-B-PILOT.md` for why the add-on failed
- `SCREEN.md` for the screens
