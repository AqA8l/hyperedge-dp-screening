# Proposed code availability

## Main manuscript, Section 9.3

The authors have prepared a research code companion containing the finite-word
reference implementations, frozen public parameter tables, input-binding
utilities and reproducibility checks. The companion includes an aggregate
audit for the registered cutoff analysis and local HDF/EHDF evaluation.
Repository release and reviewer access are pending author approval and
verification. The companion excludes third-party datasets and private
experimental records.

## Supplementary material

The cutoff audit recomputes conditional intervals from previously generated,
fixed-reference aggregate moments. In a separate internal verification,
the authors report that the audit reproduced all 80 registered R11 interval
records from the accepted R21 aggregates. These aggregates are excluded from
the code companion. The fresh-reference driver computes independent summaries.
The HDF/EHDF command evaluates deterministic structural scores against a
caller-supplied reference. The code and associated fixtures support checks of
selected components, with the limits of historical replay documented in the
coverage matrix. Repository access and the immutable remote revision will be
specified after they are confirmed.
