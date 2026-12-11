# R30/C18 reproducibility coverage

The immutable R30 kernels remain in `src/kbs_r30`. This revision adds
code-only adaptations of hash-pinned binding, cutoff arithmetic and structural
score helpers. Run `python -B scripts/verify.py` and
`python -B scripts/verify_c17.py` after installing requirements.
Also run `python -B tests/c18_structural.py`. All CI jobs use artificial data
or public parameters.

## Input binding

Create a local JSON map outside the checkout. Each entry uses a dataset as
its key and a value with `alternative` and `paths`. For ordinary inputs,
use `"alternative": "members"` with the historical extracted member path.
Enron requires ordered paths for nverts and simplices. W3C and CongressFull
use `"alternative": "archive"` with one exact archive path. All paths are
absolute. Supply required sources under their applicable terms. The Senate
canonical variant requires its historical pin and the official same-name
archive is not a substitute.

Run `python -B src/c17/convert_bound_graph.py --map ABSOLUTE_MAP --dataset NAME --output ABSOLUTE_NEW_FILE`.
The output is a local indexed edge list, with no original roster, map or
names. The command rejects mismatched bytes, an existing output and paths
inside Git checkouts. Preserve the declared public roster and bounds; this
is reference graph preparation and must not be used to infer the roster from
a private neighbor. A154 checks zero-based rows with final LF. A162 checks
the historical raw-ID serialization without final LF before emitting
zero-based rows. W3C and CongressFull check the fixed archive binding and
its canonical indexed hash. No newly acquired real inputs were verified.

## Cutoff sensitivity

`python -B scripts/audit_registered_cutoffs.py ABSOLUTE_AGGREGATE_JSON` checks
an existing R19 aggregate adapter locally. The object must provide
`plan_sha256`, `tables_sha256`, `results` and `ab_bottom_sums`. It requires
the original 20 settings, cutoffs 25/50/100, 1,024 paired triples per setting,
ordered A/B/AB reports, and both AB contrasts for IR and overlap. Required keys
and exact calculations are in `src/c17/replay_r11.py`. The checks recompute
80 conditional empirical-Bernstein endpoints using the frozen arithmetic and
validate integer statistics. The caller must establish external provenance
of the aggregate report and bottom-K totals. Keep actual aggregates off Git.

The existing `evaluate_benchmark.py --method cutoffs` generates a **fresh**
reference and descriptive summaries. It cannot generate the original
fixed-reference registered results. The paired R11 implementation is available
as an in-memory research API without cache loaders or production entropy.
Tests use deterministic artificial inputs.

The authors report that a separate internal check reproduced all 80
registered R11 intervals from the accepted R21 aggregates. Those aggregates
are not distributed. The available CI exercises artificial fixtures.

## Scores and partial protocols

`src/c17/hdf.py` implements fixed HDF/EHDF v1 scores (orders 1 and 2,
radius divisor 1). It is a nonprivate scoring helper. Tests compare bitset
distances with independent Floyd distances and scores with a separate formula.

After applying the input binding above, evaluate HDF/EHDF without drawing
selections or generating worlds:

```sh
python -B scripts/evaluate_structural.py --graph ABSOLUTE_INDEXED_GRAPH \
  --reference ABSOLUTE_LOCAL_REFERENCE_JSON --n N --k K --cap B0
```

The reference must contain integer vectors `A`, `B`, and pooled `AB` in the
bound canonical order, using the existing 300/300/600-world count convention.
Use an independently authorized reference whose roster ordering you have
verified. Score ties use increasing vertex index. Only aggregate IR,
Overlap, Excess IR and additional infections per seed are printed. This is
nonprivate descriptive evaluation and supplies no matched-selector contrasts
or statistical intervals. The distance matrices require quadratic space in
the number of vertices; use only where local memory permits.

`src/c17/ct_reference.py` and `src/c17/fresh_world_arithmetic.py` expose
original CT and A161 pure computations for local review. The artificial tests
do not establish a historical CT replay, fresh-world sample provenance, or
registered stopping-stage reproduction. No timing, classification or
historical experiment launcher is bundled.

## R30 manuscript crosswalk

| Paper location | Evidence and runnable coverage |
| --- | --- |
| §§3–6, Alg. 1, Figs. 1–2; S1, S6–S8, S18 | Frozen finite selectors and public parameters, artificial law checks; paper proofs and public witnesses remain the theoretical reference. |
| §7.1, Tables 1–2; S11.4/Table S14; S19 | R10 hash-pinned nine-graph acquisition/conversion contract. Real parity remains to be checked with authorized archive bytes; S14 is not regenerated. |
| §7.2, Table 3, Fig. 3; S8/Tables S9–S11; S14/Table S19 | PM finite-law expected utility versus OCC empirical means and ordered controls. C16 runs kernels and independent fixed-reference metrics; it does not regenerate historical summary tables or expectation enclosures. |
| §7.3, Table 4, Figs. 4–5; S4/Tables S3–S7 and Fig. S4; S12/Tables S15–S16; S13/Tables S17–S18 | PM budget paths, envelope arithmetic and low-budget OCC/MF. No fixed historical AB/HM inputs or full attribution pipeline. Arithmetic enclosures and conditional statistical intervals are distinct. |
| §7.4, Table 5; S2, S17/Figs. S7–S8 | C1–C4 projection/selector arithmetic and CT pure helpers only. Registered sequential execution and original contrast records are unresolved. |
| §7.4; S9–S10/Tables S12–S13 and Fig. S3; S22/Table S40 | Direct-extension and same-score finite/ideal controls; lawful fresh selector entry points do not recreate the original numerical certificates or negative rows. |
| §7.5, Table 6; S15/Tables S20–S23 and Fig. S5 | Independent R4 reference and matched contrasts. Fresh C16 reference generation is independent of the historical R4 streams. No R4 intervals or ordered-law enclosures were recomputed here. |
| §7.6, Table 7, Fig. 6; S19/Tables S28–S32 | W3C/CongressFull bindings and independent evaluation substrate only. Original fixed-reference 60-task run is not replayed. Selector MC SEs retain their conditional scope. |
| §7.7; S20/Tables S37–S38 | R11 paired implementation and R19 aggregate interval audit. 1,024-triple artificial smoke case and full 80-interval artificial arithmetic verification. No actual cache array or historical aggregate used. |
| §8, Table 8, Fig. 7; S5/Table S8; S16/Tables S24–S27 and Fig. S6; S19/Tables S33–S36; Fig. S1 | Original timing and resource harnesses depend on archived input and host bindings, launchers and records. C17 wall times refer to tests only. |
| §§7.2, 9.2; S11.3, S21/Table S39 | Exact HDF/EHDF structural scores and descriptive fixed-reference metric CLI tested on toys. Matched real-reference contrasts are not recomputed. |
| §9.2; S3/Tables S1–S2 and Fig. S2 | Original labels, splits, noisy release blocks, classifiers and inference artifacts are absent from the candidate. No fit or new result. |
| §9.3 | See [availability wording](c18_availability.md). Review access and publication are pending author approval. |
