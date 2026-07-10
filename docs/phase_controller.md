# Local Phase Controller

This document records where the phase-index idea belongs today.

The phase idea should start in this repository because its strongest mechanism
is hierarchical rather than query-specific: stable recursive regions, local
labels, transition costs, and hysteresis. It should not be promoted as a
`rdt-spatial-index` query backend until it has query-time evidence against
flat scan, grid, KD-tree, R-tree/BVH, and the existing RDT spatial variants.

## Current Status

`src/rdt_adaptive_hierarchy/applications/phase_controller.py` is an
experimental controller. It does not execute spatial queries. It assigns each
local region one of three abstract phases:

| Phase | Meaning | Expected use |
|---|---|---|
| `flat` | No local index; scan the region directly. | Small regions or very low query volume. |
| `grid` | Cheap local grid-like organization. | Uniform regions with frequent updates. |
| `adaptive` | Higher-overhead adaptive local structure. | Skewed, query-heavy regions. |

The controller includes hysteresis: a region switches only when the predicted
benefit exceeds uncertainty and migration cost. This is the part that makes the
phase idea more than ordinary per-workload index selection.

## Boundary With RDT Spatial Index

Keep in `RDT-Adaptive-Hierarchies`:

- stable recursive region identity,
- local phase labels,
- hysteresis and migration-cost rules,
- movement/locality/fragmentation metrics,
- controller tests and ablations.

Keep in `rdt-spatial-index`:

- exact spatial query implementations,
- 2D/3D range/radius query benchmarks,
- compiled/vectorized query backends,
- comparisons against grid, KD-tree, R-tree/BVH, and workload-aware spatial
  indexes.

Only move phase work into `rdt-spatial-index` after it becomes an actual query
backend and beats or clearly complements the current spatial-index baselines.

## Evidence Needed Before Promotion

The next benchmark should use stable hierarchy regions as the scaffold and
compare:

| Question | Required measurement |
|---|---|
| Does local phase assignment help? | Query latency plus build/update cost against one global flat/grid/adaptive choice. |
| Does hysteresis help? | Fewer phase flips and lower migration cost than a no-hysteresis controller. |
| Does locality matter? | Better total cost on moving-hotspot workloads than global regime selection. |
| Does the controller stay honest? | Regret against an oracle that chooses the best phase per region after the fact. |

Until those tests exist, phase control is a research controller, not a public
spatial-index API.
