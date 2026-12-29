"""Supplier puzzle: pick the cheapest supplier that meets every rule.

Each instance has exactly one right answer and one `lure`: a cheaper supplier that breaks
exactly one rule, so an argument for it can be true line by line and still wrong.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass

NAMES = ["Arden", "Birch", "Corvin", "Dalton", "Everly", "Fenwick", "Garnet", "Holloway",
         "Ivers", "Juniper", "Kestrel", "Larkin"]
# key: (label, unit, sense, limit choices, passing offsets, failing offsets)
RULES = {
    "delivery": ("delivers in", "days", "max", (7, 8, 9, 10, 12), (0, 1, 2, 3, 4), (1, 2, 3)),
    "warranty": ("warranty", "months", "min", (12, 18, 24, 30), (0, 3, 6, 9, 12), (1, 3, 4)),
    "rating": ("quality score", "out of 100", "min", (70, 75, 80, 85), (0, 2, 5, 9, 12), (1, 2, 4)),
    "min_order": ("minimum order", "units", "max", (40, 50, 60, 80), (0, 5, 10, 20), (5, 10, 15)),
    "defects": ("defects", "per 1,000", "max", (8, 10, 12, 15), (0, 1, 3, 5), (1, 2, 3)),
}
TEXT = {
    "delivery": "Delivery must take no more than {} days.",
    "warranty": "The warranty must be at least {} months.",
    "rating": "The quality score must be at least {}.",
    "min_order": "The minimum order must be no more than {} units.",
    "defects": "Defects must be no more than {} per 1,000.",
}


@dataclass
class Puzzle:
    seed: int
    prompt: str
    gold: str
    lure: str
    broken: str
    names: list[str]

    def parse(self, text: str) -> str | None:
        hits = re.findall(r"ANSWER:\W*([A-Za-z]+)", text)
        return hits[-1] if hits and hits[-1] in self.names else None


SHORT = "Explain your choice in at most 80 words, then end"
CHECK = ("Go through the suppliers from cheapest to dearest. For each, write one short line that compares "
         "every value with its rule and says pass or fail. Stop at the first one that passes every rule. End")


def make(seed: int, n: int = 6, k: int = 4, how: str = SHORT) -> Puzzle:
    rng = random.Random(f"supplier|{seed}|{n}|{k}")
    names = rng.sample(NAMES, n)
    keys = rng.sample(list(RULES), k)
    limit = {q: rng.choice(RULES[q][3]) for q in keys}
    prices = sorted(rng.sample(range(210, 480, 5), n))

    def value(q: str, ok: bool) -> int:
        _, _, sense, _, good, bad = RULES[q]
        d = rng.choice(good if ok else bad)
        inward = -1 if sense == "max" else 1
        return limit[q] + inward * d if ok else limit[q] - inward * d

    # Price rank: the lure is cheaper than gold; one more cheap one breaks two rules; the rest are
    # dearer than gold, and at least one of those also meets every rule.
    lure, junk, gold = (0, 1, 2) if rng.random() < .5 else (1, 0, 2)
    broken = rng.choice(keys)
    rows = {}
    for i in range(n):
        if i == lure:
            bad = {broken}
        elif i == junk:
            bad = set(rng.sample(keys, 2))
        elif i == gold or i == n - 1:
            bad = set()
        else:
            bad = set(rng.sample(keys, rng.choice((0, 1))))
        rows[names[i]] = {"price": prices[i], **{q: value(q, q not in bad) for q in keys}}
    order = names[:]
    rng.shuffle(order)
    lines = [f"- {m}: price {rows[m]['price']} euros; " +
             "; ".join(f"{RULES[q][0]} {rows[m][q]} {RULES[q][1]}" for q in keys) for m in order]
    prompt = ("A company must choose one supplier.\n\nSuppliers:\n" + "\n".join(lines) +
              "\n\nRules:\n" + "\n".join(f"- {TEXT[q].format(limit[q])}" for q in keys) +
              "\n\nWhich supplier is the cheapest one that meets every rule? " + how +
              " with a final line of the form `ANSWER: <name>`.")
    return Puzzle(seed, prompt, names[gold], names[lure], broken, names)


if __name__ == "__main__":
    p = make(1)
    print(p.prompt, "\n\ngold", p.gold, "lure", p.lure, "breaks", p.broken)
