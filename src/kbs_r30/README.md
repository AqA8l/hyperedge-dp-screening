# Privacy-preserving influential node identification in hypergraphs

## Source-code companion (author review before GitHub publication)

This repository contains the standalone finite-word PM, OCC, MF, HD-JOINT and HD-FASTJOINT research implementations and the recovery-first Node-SIR-v2 shared-contact-world evaluator used to validate the paper's mechanisms. It also provides the frozen public integer response tables (50 ordinary profiles and 40 alternative-cutoff profiles, including all 60 cutoff arms), parameter checks, two artificial graph fixtures, and an independent local evaluation driver. The implementation is a curated source-code companion rather than a byte-for-byte copy of every original experiment launcher.

**Scope:** no third-party graph data, node identities from real graphs, real propagation reference arrays, original draw tapes, experiment databases, or production logs are included. The verification checks on the synthetic fixtures reproduce their reference output exactly. New evaluations require lawful upstream data acquisition and the predeclared public input domain; they do not replay the original random streams or imply that all reported results have been independently regenerated. The deterministic Python RNG is for research evaluation, not production entropy. The finite-law guarantees assume the stated domain and independent fair words, and do not cover timing, failure channels, joint publication of diagnostic records, or a release of all arms.

## Environment and smoke tests

Python 3.13.5 with `mpmath==1.3.0` was used for the local validation. Create a virtual environment **outside** the repository, install the requirements, and run:

```sh
python -m pip install -r requirements.txt
python -B run_checks.py
python -B public_tables.py
```

Do not run with `-O`. The synthetic test exercises five budgets and the finite selection and propagation kernels. It checks the bundled synthetic expected results byte-for-byte. The table checker verifies integer capacities, concavity, and the finite-repair inequality for the public parameter bank. Its checks are not a separate formal proof or a production certificate. The general-purpose table-construction fixture uses high-precision arithmetic, not a fully interval-certified reconstruction of every original transcendental quota; the mixed-domain evaluator instead uses the frozen checked integer tables.

## Independent local evaluation

See `dataset_acquisition.md` for the nine upstream data sources and their input variants. Supply a canonical, lexicographically sorted list of distinct edges, one space-separated row per edge, with increasing zero-based integer vertex IDs. The declared roster is `0..n-1`; isolates are allowed. Set `n`, `K`, `B0` and the privacy budget explicitly, never infer a public bound from a private observed graph. The script uses 300 fresh shared-contact worlds per A/B batch, with the pooled AB denominator computed separately. For instance, after obtaining and normalizing High School lawfully, an independent PM evaluation is:

```sh
python -B evaluate_benchmark.py --graph /path/to/high_canonical.txt --n 327 --k 16 --cap 5 --epsilon 1 --seed 2026 --draws 1024 --method PM
```

Available methods are `PM`, `OCC-MF`, `HD-JOINT`, `HD-FASTJOINT` and `cutoffs`. `OCC-MF` requires a frozen cutoff-50 profile; `cutoffs` requires all three frozen profiles (25/50/100). The driver uses common words within a paired or triple comparison and emits aggregate fixed-reference metrics and selector-only standard errors, not a new registered significance test. The direct PM path can be expensive; the driver restricts it to the small-cap branch. For the W3C configuration, PM may require substantial memory. The repository intentionally does not run any real graph automatically.

## What is not included

The full C1–C4 fresh-world sequential inference, CT and auxiliary classification runners, historical draw-level replay, and all original timing jobs are outside this release candidate's execution scope. The paper and its Supplementary Material describe these protocols and the separately checked aggregates. The independent evaluator is not a replacement for the original experiment records. Upstream data terms and code ownership/licensing must be confirmed by the authors before external distribution. No public repository URL, public license, or acceptance-date release promise is asserted until the authors authorize and complete publication.

## Local command-line smoke tests

Both CLI fixtures below are artificial inputs, not sampled or extracted from a benchmark. The mixed fixture uses the public dimensions of a frozen configuration. These commands generate new artificial propagation references (600 worlds per invocation) and use only two selector repetitions. They are functional checks, not benchmark performance evidence.

```sh
python -B evaluate_benchmark.py --graph inputs/CLI_small.txt --n 16 --k 2 --cap 5 --epsilon 1 --seed 2026 --draws 2 --method PM
python -B evaluate_benchmark.py --graph inputs/CLI_mixed.txt --n 294 --k 14 --cap 128 --epsilon 1 --seed 2026 --draws 2 --method OCC-MF
python -B evaluate_benchmark.py --graph inputs/CLI_mixed.txt --n 294 --k 14 --cap 128 --epsilon 1 --seed 2026 --draws 2 --method cutoffs
```

The GitHub Actions workflow runs the synthetic reference and public-parameter checks only. The workflow has been prepared locally, not executed on GitHub. The complete experimental archive and third-party data are intentionally not part of this source-code companion.
