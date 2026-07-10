# Changelog

## Unreleased

- Added experimental `LocalPhaseController` in
  `src/rdt_adaptive_hierarchy/applications/phase_controller.py`.
- Added tests for local flat/grid/adaptive assignment, hysteresis, and
  region-level phase differences.
- Added documentation that phase/hysteresis work belongs in this hierarchy
  package until it becomes a measured spatial-query backend in the companion
  `rdt-spatial-index` repository.
- Kept the phase controller out of the top-level public API.

## 0.1.0 - 2026-05-18

- Created the initial public research package for RDT Adaptive Hierarchies.
- Added the `src/rdt_adaptive_hierarchy` package with core hierarchy, stable partitioning, coverage, residual sampling, geometry validation, and baseline modules.
- Added runnable examples, pytest coverage, benchmark entry points, concise result summaries, references, and reproducibility notes.
- Added expanded validation for stable partitioning, RDT-cover, residual sampling, geometry validation, and performance scaling.
- Added Halton and Hypothesis coverage support, expanded RDT-cover predicates, stable-partition null controls, and geometry integral checks.
- Added public links to the companion RDT Spatial Index repository for spatial-indexing provenance.
- Bounded the public claims to stable partitioning, deterministic coverage, known-form geometry validation, and research-only residual sampling.
