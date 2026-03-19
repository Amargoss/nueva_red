from assistant.runtime.evolution_backpressure import EvolutionBackpressure


def test_evolution_backpressure_blocks_under_critical_pressure():
    manager = EvolutionBackpressure()

    decision = manager.decide(
        queue_depth=60,
        cpu_load=0.6,
        memory_pressure=0.5,
    )

    assert decision.allowed is False
    assert decision.max_new_jobs == 0
