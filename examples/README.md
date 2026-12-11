# Artificial evaluations

Run `python -B scripts/verify.py --smoke-only` from the repository root. This uses
the two artificial CLI edge lists in `src/kbs_r30/inputs/` and the public arguments
in `configs/synthetic_cli.json`. It exercises PM, OCC–MF and the 25/50/100 cutoff
comparison. No examples retrieve real datasets.
