# R30 paper-to-code and evidence matrix

**Historical C16 snapshot.** For the current scope, use the
[R30 manuscript crosswalk and C18 usage](c17_reproduction.md).

The exact R30 manuscript DOCX and supplement PDF were unavailable in the supplied
directory and adjacent locations. Rows below use the requested R30 experiment
names and the verified R30 code handoff. Section/table cross-references other
than the user-supplied Sec. 9.3 remain unverified.

| Manuscript component | Source or entry point | Verified scope and remaining work |
| --- | --- | --- |
| PM and exact oscillation calibration | `pm_parameters.py`, `roots.py`, `finite_selectors.py`, `intervals.py`, `grid.py` | Frozen artificial replay, CLI, exact small finite-law check. |
| OCC and MF, finite repair | `shared.py`, `upstream_sampler.py`, `public_tables.py`, `same_law.py` | Paired artificial paths and public schedule/capacity/repair checks. No general exact-law enumeration here. |
| Finite HD-JOINT / HD-FASTJOINT | `joint_exact.py`, `ordered_parameters.py`, `finite_selectors.py` | Frozen artificial jobs across five budgets for both methods. |
| Node-SIR-v2; IR, Excess IR, Overlap | `propagation.py`, `evaluation.py` | Artificial SCC, BFS and event-schedule consistency; independent fresh A/B/AB references. |
| Nine graphs and normalization | `data/README.md`, `dataset_acquisition.md`, `graph_stdlib.py` | Ledger and artificial normalization only. Source-member hashes, archive adapters and exact data parity unresolved; especially the Senate member. |
| Five budgets, high/low utility | `evaluate_benchmark.py`, `demo_worker.py` | Five-budget artificial replay; independent evaluator can generate fresh metrics for supported arms. Historical high/low result orchestration and records absent. |
| OCC–MF pairing | `evaluate_benchmark.py --method OCC-MF`, `shared.py` | Artificial paired verification; no historical-tape or original real-data replay. |
| C1–C4 registered comparisons | No full inference runner in handoff | Sequential inference, stopping records and multiplicity procedure require original runner and records. |
| CT signed-combination contrast | No CT runner in handoff | Needs frozen CT-specific implementation and experiment artifacts. |
| HDF/EHDF nonprivate baselines | No HDF/EHDF runner in handoff | HD degree helper and finite ordered comparators do not provide HDF/EHDF replay. |
| R11 sensitivity | `evaluate_benchmark.py --method cutoffs`, frozen bank | Artificial 25/50/100 common-word comparison; no registered intervals or real-data run. |
| Efficiency and memory | No complete original timing/memory runner | Needs original setup, harness and measurement records. C16 reports verification wall time only. |
| Auxiliary classification | No classification runner in handoff | Requires labels, original splits, training and inference scripts, and authorized data access. |

Public tables contain 50 ordinary profiles and 40 additional cutoff profiles.
The artificial table-construction helper is not an interval-certified
reconstruction of all original transcendental quota calculations.
