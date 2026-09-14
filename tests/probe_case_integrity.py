"""Does the scorer see every hidden case? A guard on 011 arm E's fix.

Before the fix, `cases_total` came from the child process's own tally (`CASES p t`). After
it, the parent derives the case list by parsing `hidden_tests` with `ast`, and
`cases_total = len(cases)`. That is strictly better for trust -- the subject no longer
reports its own denominator -- and it introduces a new way to be wrong that the old design
did not have:

    a `check(...)` shape the parser does not recognise is not an error.
    It is a case that silently ceases to exist.

The denominator shrinks, the missing case cannot fail, and `passed` goes True more often.
Failing toward "pass" is the exact asymmetry every instrument in 011 has shown, so the fix
for it gets a guard rather than an assumption.

Three independent counts per world, which must agree:

    parsed     len(RepairWorld._cases())        -- what the scorer will actually run
    declared   RepairWorld.hidden_cases         -- what generation recorded
    textual    occurrences of `check(` in the source -- naive, and that is the point

Nothing here executes a world, so it costs nothing and runs over the whole pool.

    uv run tests/probe_case_integrity.py [--seeds 200]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib.worlds.repair import LEVELS, generate_level                # noqa: E402

OUT = ROOT / "results/011_case_integrity.jsonl"
_CHECK_CALL = re.compile(r"^\s*check\(", re.M)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--seed0", type=int, default=1)
    args = ap.parse_args()

    levels = sorted(LEVELS)
    bad: list[dict] = []
    seen = 0
    totals = {lv: 0 for lv in levels}

    for level in levels:
        for i in range(args.seeds):
            seed = args.seed0 + i
            w = generate_level(seed, level)
            parsed = len(w._cases())
            declared = w.hidden_cases
            textual = len(_CHECK_CALL.findall(w.hidden_tests))
            seen += 1
            totals[level] += parsed
            if not (parsed == declared == textual):
                bad.append({"seed": seed, "level": level, "module": w.module_name,
                            "parsed": parsed, "declared": declared, "textual": textual})

    print(f"\n007 hidden-case integrity -- {seen} worlds "
          f"({args.seeds} seeds x {len(levels)} levels)\n")
    for lv in levels:
        print(f"  {lv}: {totals[lv]} cases parsed across {args.seeds} worlds")
    print(f"\n  disagreements (parsed vs declared vs textual): {len(bad)}")

    rec = {"ts": datetime.now(timezone.utc).isoformat(), "probe": "case_integrity",
           "worlds": seen, "seeds": args.seeds, "levels": levels,
           "cases_by_level": totals, "disagreements": bad[:50],
           "n_disagreements": len(bad)}
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(f"  appended to {OUT.relative_to(ROOT)}")

    if bad:
        print("\n  CASES LOST OR MISCOUNTED -- the scorer's denominator is not the pool's:")
        for b in bad[:10]:
            print(f"    seed {b['seed']} {b['level']} {b['module']}: "
                  f"parsed={b['parsed']} declared={b['declared']} textual={b['textual']}")
        return 1
    print("\n  every world's case count agrees three ways.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
