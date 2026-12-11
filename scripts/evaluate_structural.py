"""Evaluate HDF/EHDF locally against a supplied fixed reference. No simulation."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/p) for p in ("src/c18", "src/c17", "src/kbs_r30")]
from evaluate_benchmark import read_graph
from structural_metrics import evaluate
from verify_inputs import checked


def local_input(path):
    path = checked(path)
    if path.resolve().is_relative_to(ROOT) or path.stat().st_size > 512 * 1024 * 1024:
        raise ValueError("Invalid local input location or size")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    for name in ("n", "k", "cap"):
        parser.add_argument("--"+name, required=True, type=int)
    args = parser.parse_args()
    try:
        if not 0 < args.k < args.n or not 2 <= args.cap <= args.n:
            raise ValueError("Invalid public domain")
        graph = read_graph(local_input(args.graph), args.n, args.cap)
        reference = json.loads(local_input(args.reference).read_bytes())
        result = evaluate(args.n, args.k, graph, reference)
    except (OSError, TypeError, ValueError) as error:
        print(json.dumps({"status":"BLOCKED","error_type":type(error).__name__}),file=sys.stderr)
        return 1
    print(json.dumps({
        "scope":"nonprivate descriptive metrics on caller-supplied fixed reference",
        "reference_provenance_verified":False, "worlds_generated":0, "selector_draws":0,
        "metrics":result,
    },sort_keys=True,indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
