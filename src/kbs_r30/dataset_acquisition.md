# Benchmark acquisition guide (review candidate)

Obtain the exact version from its upstream maintainer subject to applicable terms. Do not redistribute the data on the basis of this list. Upstream URLs and counts are copied from the previously reviewed R10 ledger; this package does not independently retrieve or verify the nine real datasets. Keep inputs outside the code directory.

| Dataset | Upstream | Required variant | n | canonical edges | public cap |
|---|---|---|---:|---:|---:|
| High | [contact-high-school.zip](https://www.cs.cornell.edu/~arb/data/contact-high-school-labeled/) | Static labelled release; not the temporal event stream. | 327 | 7818 | 5 |
| Primary | [contact-primary-school.zip](https://www.cs.cornell.edu/~arb/data/contact-primary-school-labeled/) | Static labelled release; not the temporal event stream. | 242 | 12704 | 5 |
| Enron | [email-Enron.tar.gz](https://www.cs.cornell.edu/~arb/data/email-Enron/) | Size <=25 temporal simplices; not full, projected, or phs archive. Exact nverts then simplices required. | 143 | 1457 | 25 |
| Algebra | [cat-edge-algebra-questions.zip](https://www.cs.cornell.edu/~arb/data/cat-edge-algebra-questions/) | Use hyperedges member only if pinned SHA matches. | 423 | 980 | 128 |
| Geometry | [cat-edge-geometry-questions.zip](https://www.cs.cornell.edu/~arb/data/cat-edge-geometry-questions/) | Use hyperedges member only if pinned SHA matches. | 580 | 888 | 256 |
| Senate | [senate-bills.zip](https://www.cs.cornell.edu/~arb/data/senate-bills/) | Official 29157-record source differs from pinned 21721-row normalized member. Do not replace by same-name file. | 294 | 21721 | 128 |
| Music | [cat-edge-music-blues-reviews.zip](https://www.cs.cornell.edu/~arb/data/cat-edge-music-blues-reviews/) | Use blues review group edge member, not raw Amazon reviews. | 1106 | 686 | 128 |
| W3C | [phs-email-W3C.zip](https://www.cs.cornell.edu/~arb/data/phs-email-W3C/) | Require exact core-fringe archive; no email addresses or labels exported. | 14317 | 19821 | 25 |
| CongressFull | [congress-bills-full.tar.gz](https://www.cs.cornell.edu/~arb/data/congress-bills/) | Use unrestricted FULL simplices archive, not <=25 or projection. Cornell summary counts refer to restricted version. | 1718 | 104039 | 512 |

## Input contract for the local evaluation driver

Obtain the exact variant lawfully and normalize it offline to one whitespace-separated edge per line, zero-based vertex IDs in the fixed public roster `0..n-1`. Sort vertices within each edge and sort/deduplicate the edge list; retain only legal sizes 2 through the predeclared B0. The driver rejects noncanonical files and does not infer n or B0 from the graph. A canonicalized input is not by itself a proof of equivalence to the paper's original input. The Senate source discrepancy must not be ignored.

For an independent evaluation, specify the declared public n, K and B0, the budget, and an explicit seed. The script generates two fresh 300-world reference batches and evaluates the declared arms. It never claims to recreate the historical random streams. See README for limitations.

No third-party dataset, original propagation reference, production random words, or private output is included. Follow the upstream access, attribution, and redistribution terms.
