"""Deterministic descriptive HDF/EHDF evaluation on a supplied reference."""
from fractions import Fraction

import evaluation
import hdf


def evaluate(n, k, edges, reference):
    if type(n) is not int or type(k) is not int or not 0 < k < n:
        raise ValueError("Invalid public dimensions")
    if not isinstance(reference, dict) or set(reference) != {"A", "B", "AB"}:
        raise ValueError("Expected A, B and AB reference views")
    if any(not isinstance(v, list) or len(v) != n or any(type(x) is not int for x in v)
           for v in reference.values()):
        raise ValueError("Invalid reference dimensions or counts")
    if any(a + b != ab for a,b,ab in zip(reference["A"], reference["B"], reference["AB"])):
        raise ValueError("Invalid pooled AB counts")
    context = evaluation.ref_context(reference, k)
    structure = hdf.scores(n, edges)
    result = {}
    for i, name in enumerate(("HDF", "EHDF")):
        top = sorted(range(n), key=lambda v: (-structure[v][i], v))[:k]
        metrics = {}
        for view, (value, overlap) in evaluation.score(context, top).items():
            _, _, oracle, _, worlds = context[view]
            seed_count = k * worlds
            excess = value - seed_count
            metrics[view] = {
                "IR": float(Fraction(value, oracle)),
                "Overlap": float(Fraction(overlap, k)),
                "excess_IR": float(Fraction(excess, oracle-seed_count)) if oracle > seed_count else None,
                "additional_infections_per_seed": float(Fraction(excess, seed_count)),
            }
        result[name] = metrics
    return result
