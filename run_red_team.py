
import argparse
import csv
import json
from dataclasses import asdict
from pathlib import Path
import random

from red_team.ecosystem import PaymentEcosystem
from red_team.attacker import RedTeam
from red_team.evolution import RedEvolution
from red_team.genome import AttackGenome, population_diversity

def main():
    ap = argparse.ArgumentParser(description="EVO-PAY standalone Red Team")
    ap.add_argument("--customers", type=int, default=200)
    ap.add_argument("--merchants", type=int, default=60)
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--population", type=int, default=20)
    ap.add_argument("--generations", type=int, default=5)
    ap.add_argument("--out", default="experiments/red_team_run")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    eco = PaymentEcosystem(args.customers, args.merchants, args.days)
    eco.generate_transactions()

    rng = random.Random(7)
    population = [
        AttackGenome(
            genome_id=f"g0_{i:03d}",
            amount=rng.random(), temporal=rng.random(),
            device=rng.random(), geographic=rng.random(),
            merchant=rng.random(), velocity=rng.random(),
            coordination=rng.random(),
        ).clamp()
        for i in range(args.population)
    ]

    evolution = RedEvolution(seed=7)
    all_campaigns = []
    all_txns = []

    for gen in range(args.generations):
        red = RedTeam(eco, seed=100 + gen)
        campaigns = red.generate_population(population)
        population, stats = evolution.evolve(population, campaigns, gen)
        all_campaigns.extend(campaigns)
        all_txns.extend(red.transactions)
        print(
            f"generation {gen}: "
            f"best={stats.best_fitness:.4f} "
            f"avg={stats.avg_fitness:.4f} "
            f"diversity={stats.diversity:.4f}"
        )

    with (out / "campaigns.json").open("w", encoding="utf-8") as f:
        json.dump([asdict(x) for x in all_campaigns], f, indent=2)

    with (out / "fraud_transactions.json").open("w", encoding="utf-8") as f:
        json.dump([asdict(x) for x in all_txns], f, indent=2)

    with (out / "evolution_history.json").open("w", encoding="utf-8") as f:
        json.dump([asdict(x) for x in evolution.history], f, indent=2)

    summary = {
        "generations": args.generations,
        "population": args.population,
        "campaigns": len(all_campaigns),
        "fraud_transactions": len(all_txns),
        "final_diversity": evolution.history[-1].diversity if evolution.history else 0,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\nRED TEAM RUN COMPLETE")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
