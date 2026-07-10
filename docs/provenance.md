# Provenance

This repository is a cleaned package derived from earlier local RDT experiments and benchmark runs. Original notebooks, Google Drive files, extraction archives, and unrelated repositories are not part of this package.

## Conceptual Origin

The Recursive Division Tree line of work began with Steven Reid's Zenodo preprint *Recursive Division Tree: A Log-Log Algorithm for Integer Depth*, DOI `10.5281/zenodo.18012166`. That preprint treated RDT as an integer-depth construction. This repository narrows the idea into a software framework over finite numeric point sets: cells, depth, paths, stable labels, resize operations, and deterministic coverage schedules.

The repository should therefore be cited as a later computational framework derived from the RDT research line, not as a replacement for the integer-depth preprint.

## Companion RDT Spatial Index Repository

The companion repository [RDT Spatial Index](https://github.com/RRG314/rdt-spatial-index) contains the practical range-query and kNN-oriented spatial-index implementations, including `RDTIndex`, `RDTFastIndex`, optimized variants, tests, and publication-oriented benchmark artifacts.

This package does not copy that repository's code. It cites it as the related spatial-index branch of the RDT research line. The distinction matters:

- `rdt-spatial-index` focuses on spatial indexing, range queries, kNN-style access patterns, and backend performance.
- `RDT-Adaptive-Hierarchies` focuses on stable partition resize, deterministic coverage, and bounded hierarchy diagnostics.

The shared idea is recursive subdivision with depth/path metadata. The supported claims are different and should be evaluated with different benchmarks.

## Active Code

| Current file | Source lineage | Status |
|---|---|---|
| `src/rdt_adaptive_hierarchy/core/hierarchy.py` | RDT competitive benchmark implementation, polished into the active hierarchy API | active |
| `src/rdt_adaptive_hierarchy/core/rdt_v1.py` | frozen RDT-v1 reference behavior | active reference |
| `src/rdt_adaptive_hierarchy/applications/stable_partition.py` | stable partition experiments promoted into package code | active |
| `src/rdt_adaptive_hierarchy/applications/cover.py` | deterministic coverage experiments promoted into package code | active |
| `src/rdt_adaptive_hierarchy/applications/residual_sampler.py` | residual sampling experiments | research-only |
| `src/rdt_adaptive_hierarchy/applications/geometry_validation.py` | recursive-depth geometry validation experiments | experimental |
| `src/rdt_adaptive_hierarchy/applications/phase_controller.py` | local phase/hysteresis controller derived from the spatial-index phase idea | research-only |

## Related Repositories

| Repository | Role |
|---|---|
| <https://github.com/RRG314/rdt-spatial-index> | Companion spatial-index implementation and benchmarks |
| <https://github.com/RRG314/Recursive-Division-Tree-Algorithm--Preprint> | Earlier RDT integer-depth/preprint repository |

## Result Artifacts

| Artifact | Command/source | Seed range |
|---|---|---|
| `results/raw/reproduce_deep_5seed_2026-05-18/` | `python -m rdt_adaptive_hierarchy.benchmarks.reproduce_evidence --seed 0 --seeds 5 --deep` before cleanup | 0..4 |
| `results/raw/ablation_5seed_2026-05-18/` | ablation benchmark before cleanup | 0..4 |
| `results/raw/artifact_performance_5seed_2026-05-18/` | artifact/performance benchmark before cleanup | 0..4 |
| `results/raw/real_public_data_2026-05-18/` | real public data benchmark before cleanup | seed 0 |
| `results/raw/geometry_validation_2026-05-18/` | geometry validation benchmark before cleanup | deterministic |

## Public Data Sources

| Dataset | Source | Use |
|---|---|---|
| California Housing | scikit-learn `fetch_california_housing` | real geospatial partition and residual field |
| NAB ambient temperature | Numenta Anomaly Benchmark | drift diagnostic and CSV corpus |
| Project Gutenberg Alice | Project Gutenberg ebook 11 | text compression corpus |

Downloaded cache files are intentionally not tracked. Rerun commands should fetch public data as needed.
