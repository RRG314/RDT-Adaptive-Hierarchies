from rdt_adaptive_hierarchy.applications.phase_controller import (
    PHASE_ADAPTIVE,
    PHASE_FLAT,
    PHASE_GRID,
    LocalPhaseController,
    LocalPhaseStats,
    PhaseControllerConfig,
)


def test_low_query_region_prefers_flat_scan():
    controller = LocalPhaseController()
    stats = LocalPhaseStats(point_count=200, query_count=1, selectivity=0.1)
    assert controller.choose_phase(stats).phase == PHASE_FLAT


def test_uniform_frequently_updated_region_prefers_grid():
    controller = LocalPhaseController()
    stats = LocalPhaseStats(
        point_count=10_000,
        query_count=120,
        selectivity=0.01,
        update_fraction=0.45,
        density_cv=0.05,
    )
    assert controller.choose_phase(stats).phase == PHASE_GRID


def test_clustered_query_heavy_region_prefers_adaptive():
    controller = LocalPhaseController()
    stats = LocalPhaseStats(
        point_count=10_000,
        query_count=600,
        selectivity=0.02,
        update_fraction=0.02,
        density_cv=4.0,
    )
    assert controller.choose_phase(stats).phase == PHASE_ADAPTIVE


def test_hysteresis_keeps_previous_phase_when_advantage_is_small():
    controller = LocalPhaseController(
        PhaseControllerConfig(hysteresis_fraction=0.50, uncertainty_fraction=0.10)
    )
    stats = LocalPhaseStats(
        point_count=10_000,
        query_count=150,
        selectivity=0.01,
        update_fraction=0.05,
        density_cv=0.20,
    )
    unconstrained = controller.choose_phase(stats).phase
    held = controller.choose_phase(stats, previous_phase=PHASE_GRID)
    assert unconstrained != PHASE_GRID
    assert held.phase == PHASE_GRID
    assert not held.switched


def test_controller_can_assign_different_local_phases():
    controller = LocalPhaseController()
    decisions = controller.assign_local_phases(
        {
            0: LocalPhaseStats(point_count=200, query_count=1, selectivity=0.1),
            1: LocalPhaseStats(
                point_count=10_000,
                query_count=120,
                selectivity=0.01,
                update_fraction=0.45,
                density_cv=0.05,
            ),
            2: LocalPhaseStats(
                point_count=10_000,
                query_count=600,
                selectivity=0.02,
                update_fraction=0.02,
                density_cv=4.0,
            ),
        }
    )
    assert decisions[0].phase == PHASE_FLAT
    assert decisions[1].phase == PHASE_GRID
    assert decisions[2].phase == PHASE_ADAPTIVE


def test_neighbor_smoothing_can_preserve_coherent_boundaries():
    controller = LocalPhaseController(PhaseControllerConfig(boundary_penalty_fraction=0.30))
    region_stats = {
        0: LocalPhaseStats(point_count=5000, query_count=80, selectivity=0.02, density_cv=0.1),
        1: LocalPhaseStats(point_count=5000, query_count=80, selectivity=0.02, density_cv=0.1),
        2: LocalPhaseStats(point_count=5000, query_count=80, selectivity=0.02, density_cv=0.3),
    }
    decisions = controller.assign_local_phases(
        region_stats,
        adjacency={2: [0, 1]},
    )
    assert decisions[0].phase == decisions[1].phase
    assert decisions[2].phase == decisions[0].phase
