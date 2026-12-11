# Draft code availability language

**Historical C16 draft.** The [C18 candidate wording](c18_availability.md)
reflects pending publication and reviewer access.

## Main manuscript, Section 9.3

The R30 source-code companion is maintained in the private GitHub repository
AqA8l/hyperedge-dp-screening. The candidate includes the finite-word reference
implementations, frozen public integer parameter tables, synthetic verification
fixtures, and a driver for independent evaluation on canonicalized graphs.
Repository access is subject to author approval. The companion does not
redistribute third-party datasets or private experimental records.

## Supplementary material

The synthetic verification covers the selection and propagation kernels,
public-parameter checks, and artificial PM, OCC–MF and threshold-comparison
runs. The independent evaluation driver generates fresh single-seed references
from lawfully acquired canonical inputs rather than reproducing historical
random streams. The full registered statistical procedures, historical
timing jobs and auxiliary classification runs are outside the current
companion's replay scope. Before submission, insert a verified immutable
commit or release identifier and confirm the route for reviewer access.
