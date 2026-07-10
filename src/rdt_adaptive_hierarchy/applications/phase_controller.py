"""Experimental local phase controller for RDT hierarchy regions.

This module is intentionally not exported from the top-level package API. It
models the next research step after stable labels: keep stable recursive
regions in the hierarchy package, then decide which local operating regime a
region should use. A future spatial-index implementation may consume these
decisions, but this module does not perform spatial queries itself.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence


PHASE_FLAT = "flat"
PHASE_GRID = "grid"
PHASE_ADAPTIVE = "adaptive"
SUPPORTED_PHASES = (PHASE_FLAT, PHASE_GRID, PHASE_ADAPTIVE)


@dataclass(frozen=True)
class LocalPhaseStats:
    """Measured local state for one recursive region."""

    point_count: int
    query_count: float
    selectivity: float
    update_fraction: float = 0.0
    density_cv: float = 0.0
    memory_pressure: float = 0.0

    def __post_init__(self) -> None:
        if self.point_count < 0:
            raise ValueError("point_count must be non-negative")
        if self.query_count < 0:
            raise ValueError("query_count must be non-negative")
        if not 0.0 <= self.selectivity <= 1.0:
            raise ValueError("selectivity must be in [0, 1]")
        if not 0.0 <= self.update_fraction <= 1.0:
            raise ValueError("update_fraction must be in [0, 1]")
        if self.density_cv < 0:
            raise ValueError("density_cv must be non-negative")
        if not 0.0 <= self.memory_pressure <= 1.0:
            raise ValueError("memory_pressure must be in [0, 1]")


@dataclass(frozen=True)
class PhaseControllerConfig:
    """Cost and transition parameters for the controller."""

    hysteresis_fraction: float = 0.08
    uncertainty_fraction: float = 0.04
    boundary_penalty_fraction: float = 0.03

    flat_point_query_cost: float = 1.0
    grid_fixed_build_cost: float = 180.0
    grid_build_cost: float = 0.08
    grid_query_base: float = 12.0
    grid_candidate_multiplier: float = 1.9
    grid_update_cost: float = 0.20
    grid_memory_cost: float = 0.03

    adaptive_fixed_build_cost: float = 360.0
    adaptive_build_cost: float = 0.18
    adaptive_query_base: float = 24.0
    adaptive_candidate_multiplier: float = 0.75
    adaptive_update_cost: float = 0.85
    adaptive_memory_cost: float = 0.07

    def __post_init__(self) -> None:
        for name, value in self.__dict__.items():
            if value < 0:
                raise ValueError(f"{name} must be non-negative")


@dataclass(frozen=True)
class PhaseDecision:
    """Decision for one region."""

    phase: str
    costs: dict[str, float]
    previous_phase: str | None = None
    switched: bool = False
    switch_margin: float = 0.0


class LocalPhaseController:
    """Choose local flat/grid/adaptive regimes with hysteresis.

    The cost model is deliberately simple and deterministic. It is a controller
    testbed, not a claim that these constants are universal. The model captures
    three qualitative facts that later spatial-index experiments can replace
    with measured timings:

    - flat scan has no build cost, but query cost grows with all points;
    - grid has cheap rebuild/update behavior and handles uniform regions well;
    - adaptive has higher build/update overhead but benefits from density skew.
    """

    def __init__(self, config: PhaseControllerConfig | None = None) -> None:
        self.config = config or PhaseControllerConfig()

    def estimate_costs(self, stats: LocalPhaseStats) -> dict[str, float]:
        n = float(stats.point_count)
        q = float(stats.query_count)
        cv = min(float(stats.density_cv), 8.0)
        sel = max(float(stats.selectivity), 1.0 / max(n, 1.0))
        upd = float(stats.update_fraction)
        mem = float(stats.memory_pressure)
        c = self.config

        flat = q * n * c.flat_point_query_cost

        grid_candidates = n * sel * (1.0 + c.grid_candidate_multiplier * min(cv, 2.0))
        grid = (
            c.grid_fixed_build_cost
            + c.grid_build_cost * n
            + q * (c.grid_query_base + grid_candidates)
            + c.grid_update_cost * upd * n
            + c.grid_memory_cost * mem * n
        )

        adaptive_candidates = n * sel / (1.0 + c.adaptive_candidate_multiplier * cv)
        adaptive = (
            c.adaptive_fixed_build_cost
            + c.adaptive_build_cost * n * (1.0 + 0.15 * cv)
            + q * (c.adaptive_query_base + adaptive_candidates)
            + c.adaptive_update_cost * upd * n * (1.0 + 0.25 * cv)
            + c.adaptive_memory_cost * mem * n
        )

        return {
            PHASE_FLAT: float(flat),
            PHASE_GRID: float(grid),
            PHASE_ADAPTIVE: float(adaptive),
        }

    def choose_phase(
        self,
        stats: LocalPhaseStats,
        previous_phase: str | None = None,
    ) -> PhaseDecision:
        costs = self.estimate_costs(stats)
        if previous_phase is not None and previous_phase not in costs:
            raise ValueError(f"unsupported previous phase {previous_phase!r}")

        best = min(costs, key=costs.__getitem__)
        if previous_phase is None or previous_phase == best:
            return PhaseDecision(best, costs, previous_phase, switched=False)

        previous_cost = costs[previous_phase]
        best_cost = costs[best]
        benefit = previous_cost - best_cost
        barrier = self._transition_barrier(stats, previous_cost)
        if benefit <= barrier:
            return PhaseDecision(previous_phase, costs, previous_phase, switched=False, switch_margin=benefit - barrier)
        return PhaseDecision(best, costs, previous_phase, switched=True, switch_margin=benefit - barrier)

    def assign_local_phases(
        self,
        region_stats: Mapping[int, LocalPhaseStats],
        previous_phases: Mapping[int, str] | None = None,
        adjacency: Mapping[int, Sequence[int]] | None = None,
    ) -> dict[int, PhaseDecision]:
        """Choose phases for multiple regions with optional neighbor smoothing."""

        previous_phases = previous_phases or {}
        first_pass = {
            region: self.choose_phase(stats, previous_phases.get(region))
            for region, stats in region_stats.items()
        }
        if not adjacency:
            return first_pass

        out = dict(first_pass)
        for region, neighbors in adjacency.items():
            if region not in out:
                continue
            neighbor_phases = [
                out[n].phase for n in neighbors
                if n in out and out[n].phase in SUPPORTED_PHASES
            ]
            if not neighbor_phases:
                continue
            preferred = max(SUPPORTED_PHASES, key=neighbor_phases.count)
            current = out[region].phase
            if preferred == current:
                continue
            costs = out[region].costs
            penalty = self.config.boundary_penalty_fraction * max(costs[current], 1.0)
            if costs[preferred] - costs[current] <= penalty:
                out[region] = PhaseDecision(
                    phase=preferred,
                    costs=costs,
                    previous_phase=out[region].previous_phase,
                    switched=(out[region].previous_phase is not None and preferred != out[region].previous_phase),
                    switch_margin=out[region].switch_margin,
                )
        return out

    def _transition_barrier(self, stats: LocalPhaseStats, previous_cost: float) -> float:
        migration = stats.point_count * stats.update_fraction
        return (
            self.config.hysteresis_fraction * max(previous_cost, 1.0)
            + self.config.uncertainty_fraction * max(previous_cost, 1.0)
            + migration
        )


__all__ = [
    "PHASE_ADAPTIVE",
    "PHASE_FLAT",
    "PHASE_GRID",
    "SUPPORTED_PHASES",
    "LocalPhaseController",
    "LocalPhaseStats",
    "PhaseControllerConfig",
    "PhaseDecision",
]
