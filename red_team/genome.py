
from __future__ import annotations

from dataclasses import dataclass, asdict
import random
from typing import Iterable

DIMENSIONS = (
    "amount", "temporal", "device", "geographic",
    "merchant", "velocity", "coordination",
)

@dataclass
class AttackGenome:
    genome_id: str
    amount: float = 0.0
    temporal: float = 0.0
    device: float = 0.0
    geographic: float = 0.0
    merchant: float = 0.0
    velocity: float = 0.0
    coordination: float = 0.0

    def clamp(self):
        for d in DIMENSIONS:
            setattr(self, d, max(0.0, min(1.0, float(getattr(self, d)))))
        return self

    def mutate(self, rng: random.Random, strength=.18):
        child = AttackGenome(self.genome_id + "_m", **{
            d: getattr(self, d) for d in DIMENSIONS
        })
        dim = rng.choice(DIMENSIONS)
        setattr(child, dim, getattr(child, dim) + rng.gauss(0, strength))
        # Occasionally introduce a second dimension to preserve exploration.
        if rng.random() < .35:
            dim2 = rng.choice([d for d in DIMENSIONS if d != dim])
            setattr(child, dim2, getattr(child, dim2) + rng.uniform(.05, .30))
        return child.clamp()

    def distance(self, other: "AttackGenome"):
        return sum((getattr(self, d) - getattr(other, d)) ** 2 for d in DIMENSIONS) ** .5

    def to_dict(self):
        return asdict(self)

def population_diversity(population: Iterable[AttackGenome]) -> float:
    pop = list(population)
    if len(pop) < 2:
        return 0.0
    distances = [
        pop[i].distance(pop[j])
        for i in range(len(pop))
        for j in range(i + 1, len(pop))
    ]
    return sum(distances) / len(distances)
