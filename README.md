# Hyperedge-DP screening in hypergraphs

This R30 research companion implements finite-word PM, OCC, MF, HD-JOINT
and HD-FASTJOINT, the public integer parameter checks, and the recovery-first
single-seed Node-SIR-v2 evaluator. C17 adds hash-pinned graph conversion,
registered cutoff arithmetic auditing, and HDF/EHDF reference scores. C18
adds a structural-score evaluation command on caller-supplied references. See the
[R30 crosswalk and usage](docs/c17_reproduction.md) before interpreting a
manuscript result. The C16 coverage matrix records historical baseline scope.

## Install and verify

Python 3.13.5 is the R30 reference and CI target. Create a virtual environment
outside the checkout, activate it, and run:

```sh
python -m pip install -r requirements.txt
python -m pip check
python -B scripts/verify.py
python -B scripts/verify_c17.py
python -B tests/c18_structural.py
```

Run without `-O`. The checks replay 1,911 R30 artificial assertions and 90 public
profiles, exercise the three artificial CLI configurations and check exact
finite PM probabilities on a restricted artificial domain. See
[examples](examples/README.md) for the smoke-only command. A run performs 1,200
artificial worlds in the frozen fixture and 600 per CLI case. The frozen
fixture requires a few minutes at most under its 240-second child timeout;
runtime is hardware dependent.

## Independently evaluate a graph

Read the [data guide](data/README.md), obtain the exact variant lawfully and
supply a canonical graph file outside the checkout. The driver requires explicit
public `n`, `K`, cap, and budget. For example, after obtaining the documented
High School variant:

```sh
python -B src/kbs_r30/evaluate_benchmark.py --graph PATH_TO_CANONICAL_EDGES --n 327 --k 16 --cap 5 --epsilon 1 --seed 2026 --draws 1024 --method PM
```

Supported methods are PM, OCC-MF, HD-JOINT, HD-FASTJOINT and cutoffs.
The budgets are 0.5, 1, 2, 4 and 8. The paired and cutoff paths require matching
frozen public profiles; direct PM in this driver is limited to cap 50. Each
invocation computes 600 fresh shared-contact worlds, then the requested draws.
Direct PM constructs an ESP table with up to a number of cells proportional to
nK, with multiple-precision arithmetic. Large configurations, especially W3C,
may require substantial memory; no C16 real-data resource benchmark was run.

The original R30 source is preserved byte-for-byte under `src/kbs_r30/`.
Root scripts and CI wrap that snapshot. Runnable independent evaluation covers
fresh fixed-reference summaries, including selector-only standard errors. It
does not regenerate historical draw streams, simultaneous registered intervals
or every manuscript table. No complete historical replay entry point is supplied.

The separate registered R11 audit recomputes intervals from already generated
fixed-reference aggregates. The authors report that an independent internal
check reproduced all 80 registered R11 intervals from accepted R21 aggregates.
Those aggregates are excluded from the repository. This check concerns
arithmetic reproduction. The fresh-reference evaluator uses new references
and estimates descriptive metrics.

## Privacy and distribution

The evaluation RNG is deterministic. The stated finite-law privacy result
concerns one unordered fixed-size output with independent fair input words and
the certified public domain. The evaluation driver emits research diagnostics.
Timing, failure channels, internal randomness and joint multi-arm release are
outside the single-output guarantee. See the [R30 technical overview](src/kbs_r30/README.md).
Code ownership and redistribution terms require author confirmation. No license
or public-access promise is made in this candidate.
