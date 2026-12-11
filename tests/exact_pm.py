"""Check exact finite PM masses on all neighboring graphs in a small edge family."""
from fractions import Fraction as F
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/kbs_r30"))
from finite_bridge import load
from finite_selectors import make_pm, pm_threshold

N, K, CAP = 4, 2, 3
EDGES = ((0, 1), (0, 1, 2), (1, 2, 3))
OUTPUTS = tuple(combinations(range(N), K))
GAMMA = F(1, 4096)


def law(edges, budget, modules):
    p = make_pm(N, K, CAP, budget, edges, modules)
    grid = 1 << p.q["b"]
    size = 1 << p.q["bu"]
    q, rem = divmod(size, comb(N, K))
    out = {}
    for rank, subset in enumerate(OUTPUTS):
        remaining = K
        mass = F(1)
        for i in range(N, 0, -1):
            threshold = pm_threshold(p, i, remaining)
            if i - 1 in subset:
                mass *= F(threshold, grid)
                remaining -= 1
            else:
                mass *= F(grid - threshold, grid)
        assert remaining == 0
        public_mass = F(q + (rank < rem), size)
        out[subset] = (1 - GAMMA) * mass + GAMMA * public_mass
    assert sum(out.values()) == 1 and all(x > 0 for x in out.values())
    return out, p.q["R"]


def main():
    assert __debug__
    modules = load()
    inequalities = 0
    for budget in map(F, ("0.5", "1", "2", "4", "8")):
        laws = {mask: law(tuple(e for i, e in enumerate(EDGES) if mask & (1 << i)), budget, modules)
                for mask in range(1 << len(EDGES))}
        for mask, (values, bound) in laws.items():
            for i in range(len(EDGES)):
                other, _ = laws[mask ^ (1 << i)]
                for subset in OUTPUTS:
                    assert values[subset] <= bound * other[subset], (budget, mask, i, subset)
                    inequalities += 1
    print(json.dumps({"status": "PASS", "directed_singleton_inequalities": inequalities,
                      "graphs_per_budget": 8, "budgets": 5}))


if __name__ == "__main__":
    main()
