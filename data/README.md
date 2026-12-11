# Data acquisition

The [nine-dataset acquisition ledger](../src/kbs_r30/dataset_acquisition.md)
documents upstream sources, expected canonical counts and public caps. Keep real
archives, original identities, canonical graph files and propagation references
outside the repository. Authors must confirm applicable access and redistribution
terms. The converter includes exact historical pins, while independent
real-file verification and Senate variant equivalence remain unresolved.

A [hash-pinned C17 converter](../docs/c17_reproduction.md#input-binding) is
available for authorized benchmark references. Match the member names
`hyperedges-contact-high-school.txt` and `hyperedges-contact-primary-school.txt`
for the school releases. For Enron, provide `email-Enron-nverts.txt` before
`email-Enron-simplices.txt`. The four mixed historical members are each
named `hyperedges.txt` and must match their separate pins; W3C and CongressFull
use the exact archives in the acquisition ledger.

A driver input is a lexicographically sorted list of distinct edge rows with
increasing zero-based integer IDs. Supply the public roster size, K and cap
explicitly. Isolates are permitted. See `graph_stdlib.py` in the snapshot for the
verified artificial historical-normalization example. It is not an archive parser
for all nine graphs.
