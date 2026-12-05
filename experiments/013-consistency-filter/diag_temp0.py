"""013 post-hoc diagnostic 2 (2026-12-04): is the ollama 0.40.19 drop in the sampler or the engine?

Greedy decoding (temperature 0) bypasses top_k/top_p/min_p/repeat-penalty defaults. Replay the
50 stored qwen2.5 depth-4 prompts from results/probe_depth_curve.jsonl (ollama 0.30.10, bare
prompt, temperature 0, max_tokens 400, seed = task seed -- tests/_lab.py run_cell defaults)
on today's ollama with identical arguments.
  temp-0 accuracy also drops  -> engine / numerics, not sampling defaults
  temp-0 accuracy holds       -> sampling defaults changed; pin them and re-test temp 0.7
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from _lab import require                              # noqa: E402
from lib.tasks import generate                        # noqa: E402
from lib.trace import Episode, TraceWriter, read      # noqa: E402

MODEL, MAX_TOK = "ollama:qwen2.5", 400
RUNS = Path(__file__).parent / "runs"
STEM = "013_diag_temp0"


def stored():
    out = {}
    for r in read(ROOT / "results/probe_depth_curve.jsonl"):
        c = r["config"]
        if c.get("label") == "qwen2.5 d=4" and c["temperature"] == 0.0:
            assert "above" in c["difficulty"]
            out[r["seed"]] = r
    return out


def run() -> None:
    old = stored()
    require(MODEL)
    from lib.models import Ollama
    b = Ollama("qwen2.5", options={})   # server defaults, as originally run
    w = TraceWriter(STEM, results_dir=RUNS)
    for i, (seed, r) in enumerate(sorted(old.items())):
        t = generate("multi_hop", seed, **r["config"]["difficulty"])
        assert t.prompt == r["steps"][0]["state_before"], "prompt drifted from stored"
        ep = Episode(task_id=t.task_id, seed=seed,
                     config={"experiment": "013", "phase": "diag_temp0", "model": MODEL,
                             "temperature": 0.0, "max_tokens": MAX_TOK, "prompt": "bare",
                             "difficulty": t.difficulty, "sample_seed": seed, "post_hoc": True})
        c = b.complete(t.prompt, temperature=0.0, max_tokens=MAX_TOK, seed=seed)
        parsed, fmt_ok = t.parse(c.text)
        ep.step(state_before=t.prompt, action=c.text, tokens_in=c.tokens_in,
                tokens_out=c.tokens_out, latency_ms=c.latency_ms,
                meta={"parsed": parsed, "format_ok": fmt_ok, "error": c.error})
        ep.finish()
        w.write(ep)
        print(f"\r  temp0 {i + 1}/{len(old)}", end="", flush=True)
    print()


def report() -> None:
    old = stored()
    new = {r["seed"]: r for r in read(RUNS / f"{STEM}.jsonl")}
    seeds = sorted(new)
    gold = {s: generate("multi_hop", s, **old[s]["config"]["difficulty"]).answer for s in seeds}
    o = [old[s]["steps"][0]["meta"]["parsed"] == gold[s] for s in seeds]
    n = [new[s]["steps"][0]["meta"]["parsed"] == gold[s] for s in seeds]
    same = sum(old[s]["steps"][0]["action"] == new[s]["steps"][0]["action"] for s in seeds)
    diffs = [int(b) - int(a) for a, b in zip(o, n)]
    rng = random.Random(13)
    means = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(10_000))
    print(f"temp 0, bare, n={len(seeds)}: ollama 0.30.10 {sum(o) / len(o):.3f}  "
          f"0.40.19 {sum(n) / len(n):.3f}  change {sum(diffs) / len(diffs):+.3f} "
          f"95% CI [{means[250]:+.3f}, {means[9749]:+.3f}]")
    print(f"  identical text {same}/{len(seeds)}; right->wrong {diffs.count(-1)}, "
          f"wrong->right {diffs.count(1)}")
    to = [old[s]["steps"][0]["tokens_out"] for s in seeds]
    tn = [new[s]["steps"][0]["tokens_out"] for s in seeds]
    print(f"  mean tokens_out {sum(to) / len(to):.0f} -> {sum(tn) / len(tn):.0f}")


# Variant phase: greedy text identity under pinned options. repeat_penalty acts on logits
# before argmax, so unlike top_k/top_p it can change temperature-0 output. Identity with the
# stored text is a sharper signal than accuracy. First 10 stored prompts per variant.
VARIANTS = {
    "pinned-classic": {"repeat_penalty": 1.1, "repeat_last_n": 64},
    "no-penalty": {"repeat_penalty": 1.0},
    "classic+topk": {"repeat_penalty": 1.1, "repeat_last_n": 64, "top_k": 40, "top_p": 0.9},
}
NV = 10


def variants() -> None:
    from lib.models import Ollama
    old = stored()
    w = TraceWriter(f"{STEM}_opts", results_dir=RUNS)
    for name, opts in VARIANTS.items():
        b = Ollama("qwen2.5", options=opts)
        for seed, r in sorted(old.items())[:NV]:
            t = generate("multi_hop", seed, **r["config"]["difficulty"])
            ep = Episode(task_id=t.task_id, seed=seed,
                         config={"experiment": "013", "phase": "diag_temp0_opts",
                                 "model": MODEL, "variant": name, "options": opts,
                                 "temperature": 0.0, "max_tokens": MAX_TOK,
                                 "difficulty": t.difficulty, "post_hoc": True})
            c = b.complete(t.prompt, temperature=0.0, max_tokens=MAX_TOK, seed=seed)
            parsed, fmt_ok = t.parse(c.text)
            ep.step(state_before=t.prompt, action=c.text, tokens_in=c.tokens_in,
                    tokens_out=c.tokens_out, latency_ms=c.latency_ms,
                    meta={"parsed": parsed, "format_ok": fmt_ok, "error": c.error})
            ep.finish()
            w.write(ep)
    new = {r["seed"]: r for r in read(RUNS / f"{STEM}.jsonl")}
    rows = [("server default", [new[s] for s, _ in sorted(old.items())[:NV]])]
    recs = list(read(RUNS / f"{STEM}_opts.jsonl"))
    rows += [(n, [r for r in recs if r["config"]["variant"] == n]) for n in VARIANTS]
    for name, rs in rows:
        same = sum(r["steps"][0]["action"] == old[r["seed"]]["steps"][0]["action"] for r in rs)
        pre = sum(r["steps"][0]["action"][:200] == old[r["seed"]]["steps"][0]["action"][:200]
                  for r in rs)
        print(f"  {name:<16} identical {same}/{len(rs)}  same first 200 chars {pre}/{len(rs)}")


if __name__ == "__main__":
    {"run": run, "report": report, "variants": variants}[sys.argv[1]]()
