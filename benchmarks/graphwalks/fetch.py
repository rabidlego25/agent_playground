"""Fetch the short end of openai/graphwalks (MIT) as JSONL, via the HF dataset-server API.

Only rows under MAX_CHARS are fetched: ~20k chars is ~6k tokens, which fits a num_ctx of
8192 on this machine with room for a reasoning trace. No `datasets` dependency.
Fetched 2026-11-29: 350 rows under 20,000 chars of 1,150.

Usage:  uv run benchmarks/graphwalks/fetch.py   ->  benchmarks/graphwalks/data/short.jsonl
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

MAX_CHARS = 20_000
OUT = Path(__file__).parent / "data" / "short.jsonl"
BASE = "https://datasets-server.huggingface.co/filter"


def page(offset: int) -> dict:
    q = urllib.parse.urlencode({"dataset": "openai/graphwalks", "config": "default",
                                "split": "train", "where": f'"prompt_chars"<{MAX_CHARS}',
                                "offset": offset, "length": 100})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(f"{BASE}?{q}", timeout=120) as r:
                return json.load(r)
        except OSError:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"offset {offset} failed")


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    rows, off = [], 0
    while True:
        d = page(off)
        got = [r["row"] | {"row_idx": r["row_idx"]} for r in d["rows"]]
        rows += got
        off += len(got)
        if not got or off >= d["num_rows_total"]:
            break
    with OUT.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"{len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()
