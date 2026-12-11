# Data acquisition

The [nine-dataset acquisition ledger](../src/kbs_r30/dataset_acquisition.md)
documents upstream sources, expected canonical counts and public caps. Keep real
archives, original identities, canonical graph files and propagation references
outside the repository. Authors must confirm applicable access and redistribution
terms. The ledger is a starting point; exact source-member hashes and normalized
Senate equivalence remain unresolved in the supplied materials.

A driver input is a lexicographically sorted list of distinct edge rows with
increasing zero-based integer IDs. Supply the public roster size, K and cap
explicitly. Isolates are permitted. See `graph_stdlib.py` in the snapshot for the
verified artificial historical-normalization example. It is not an archive parser
for all nine graphs.
