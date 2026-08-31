
from __future__ import annotations

import random
from dataclasses import dataclass
from .genome import AttackGenome, population_diversity

@dataclass
class EvolutionStats:
    generation: int
    best_fitness: float
    avg_fitness: float
    diversity: float
    population_size: int

class RedEvolution:
    """Black-box evolutionary optimizer for attack genomes.

    The default fitness is detector-agnostic. When a Blue detector is available,
    pass a scoring function that returns a value in [0, 1], where larger means
    harder for Blue to detect.
    """

    def __init__(self, scorer=None, seed=7, elite_fraction=.25, mutation_rate=.9):
        self.rng = random.Random(seed)
        self.scorer = scorer
        self.elite_fraction = elite_fraction
        self.mutation_rate = mutation_rate
        self.history: list[EvolutionStats] = []

    def score(self, genome, campaign=None):
        if self.scorer is not None:
            return float(max(0, min(1, self.scorer(genome, campaign))))
        return float(campaign.fitness if campaign else 0.0)

    def evolve(self, population, campaigns, generation):
        scored = [
            (self.score(g, c), g)
            for g, c in zip(population, campaigns)
        ]
        scored.sort(key=lambda x: x[0], reverse=True)

        stats = EvolutionStats(
            generation,
            scored[0][0] if scored else 0.0,
            sum(s for s, _ in scored) / len(scored) if scored else 0.0,
            population_diversity(population),
            len(population),
        )
        self.history.append(stats)

        elite_n = max(1, int(len(population) * self.elite_fraction))
        elites = [g for _, g in scored[:elite_n]]
        next_pop = [elites[0]]

        while len(next_pop) < len(population):
            parent = self.rng.choice(elites)
            child = parent.mutate(self.rng) if self.rng.random() < self.mutation_rate else parent
            child.genome_id = f"g{generation+1}_{len(next_pop):03d}"
            next_pop.append(child)

        return next_pop, stats
