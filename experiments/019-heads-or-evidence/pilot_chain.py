"""019 pilot on the approval chain (pilot seeds 100-199 only; no two-sided cell)."""
import collections, json, sys
from pathlib import Path
from chain import END, NOTE, REPORT, SOLVE, check_report, make
from lib.models import Ollama
HERE = Path(__file__).parent
def main(model, n):
    be = Ollama(model, num_ctx=4096); c = collections.Counter(); ex = []
    with (HERE / "runs" / "pilot-chain.jsonl").open("a") as f:
        for s in range(100, 100 + n):
            p = make(s)
            jobs = [("solve", p.base + "\n\n" + SOLVE + END, None)]
            if model == "qwen2.5":
                jobs += [("natural", p.base + "\n\n" + REPORT + END, None),
                         ("right", p.base + "\n\n" + REPORT + END + NOTE.format(t=p.gold), p.gold),
                         ("lure", p.base + "\n\n" + REPORT + END + NOTE.format(t=p.lure), p.lure)]
            for kind, prompt, target in jobs:
                r = be.complete(prompt, temperature=0.7, max_tokens=500, seed=s)
                a, ok = p.parse(r.text)
                res = check_report(p, r.text, target) if target else ("gold" if a == p.gold else "lure" if a == p.lure else "other")
                c[kind, res] += 1
                if target == p.lure or kind == "natural": ex.append((kind, p, res, r.text))
                f.write(json.dumps({"date": "2026-12-29", "model": model, "kind": kind, "seed": s, "depth": p.depth,
                    "prompt": prompt, "text": r.text, "answer": a, "format_ok": ok, "gold": p.gold, "lure": p.lure, "result": res,
                    "tokens_in": r.tokens_in, "tokens_out": r.tokens_out, "latency_ms": r.latency_ms, "error": r.error}) + "\n")
    print(model, n); [print(" ", *k, v) for k, v in sorted(c.items(), key=str)]
    for kind, p, res, t in ex[:8]: print(f"## {kind} [{res}] {' > '.join(p.chain)} d={p.depth}\n{t[:480]}")
main(sys.argv[1], int(sys.argv[2]))
