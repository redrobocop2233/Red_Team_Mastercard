
from __future__ import annotations

import random
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta

from .ecosystem import (
    PaymentEcosystem, Customer, Account, Merchant,
    CITIES, MERCHANT_CATEGORIES, new_id,
)
from .genome import AttackGenome

@dataclass
class FraudTransaction:
    transaction_id: str
    campaign_id: str
    customer_id: str
    account_id: str
    device_id: str
    merchant_id: str
    amount: float
    timestamp: str
    city: str
    category: str
    channel: str
    label: int
    primitives_used: list[str]
    genome_id: str

@dataclass
class AttackCampaign:
    campaign_id: str
    customer_id: str
    genome_id: str
    primitives: list[str]
    num_transactions: int
    gain: float
    realism: float
    novelty: float
    detectability_proxy: float
    fitness: float

class RedTeam:
    """Generate realistic synthetic fraud campaigns from behavioral genomes."""

    def __init__(self, ecosystem: PaymentEcosystem, seed=7):
        self.eco = ecosystem
        self.rng = random.Random(seed)
        self.campaigns: list[AttackCampaign] = []
        self.transactions: list[FraudTransaction] = []

    def genome_to_primitives(self, g: AttackGenome) -> list[str]:
        mapping = {
            "amount": "amount_spike",
            "temporal": "odd_hour",
            "device": "device_switch",
            "geographic": "geo_anomaly",
            "merchant": "category_drift",
            "velocity": "velocity_burst",
            "coordination": "multi_account_coordination",
        }
        return [mapping[d] for d in mapping if getattr(g, d) >= .45]

    def generate_campaign(self, genome: AttackGenome, customer: Customer | None = None):
        customer = customer or self.rng.choice(self.eco.customers)
        primitives = self.genome_to_primitives(genome)

        # A genome with no strong dimension still produces a low-signal baseline.
        n = self.rng.randint(2, 5) if genome.velocity >= .45 else self.rng.randint(1, 3)
        campaign_id = new_id("camp")
        account = self._account(customer)

        base = datetime(2026, 4, 1) + timedelta(
            days=self.rng.randint(0, self.eco.num_days - 1)
        )
        generated = []
        gain = 0.0

        for i in range(n):
            device = self._device(account, genome)
            city = self._city(customer, genome)
            merchant, category = self._merchant(customer, city, genome)
            amount = self._amount(customer, genome)
            ts = self._timestamp(base, i, genome)
            txn = FraudTransaction(
                new_id("ftxn"), campaign_id, customer.customer_id, account.account_id,
                device, merchant.merchant_id, amount, ts.isoformat(), city, category,
                self.rng.choice(["card", "upi", "wallet", "bank_transfer"]), 1,
                primitives, genome.genome_id,
            )
            generated.append(txn)
            gain += amount

        realism = self._realism(customer, generated, genome)
        novelty = min(1.0, sum(getattr(genome, d) > .55 for d in (
            "amount", "temporal", "device", "geographic", "merchant",
            "velocity", "coordination"
        )) / 4)
        detectability_proxy = min(
            1.0, sum(getattr(genome, d) for d in (
                "amount", "temporal", "device", "geographic", "merchant",
                "velocity", "coordination"
            )) / 4.0
        )
        # This is a proxy until a Blue detector is connected.
        fitness = (
            0.45 * realism +
            0.25 * novelty +
            0.30 * (1.0 - detectability_proxy)
        )

        campaign = AttackCampaign(
            campaign_id, customer.customer_id, genome.genome_id, primitives,
            n, round(gain, 2), round(realism, 4), round(novelty, 4),
            round(detectability_proxy, 4), round(fitness, 4)
        )
        self.campaigns.append(campaign)
        self.transactions.extend(generated)
        return campaign, generated

    def _account(self, customer):
        return self.rng.choice([a for a in self.eco.accounts if a.customer_id == customer.customer_id])

    def _device(self, account, g):
        return new_id("dev") if g.device >= .45 else self.rng.choice(account.device_ids)

    def _city(self, customer, g):
        if g.geographic >= .45:
            return self.rng.choice([c for c in CITIES if c != customer.home_city])
        return customer.home_city

    def _merchant(self, customer, city, g):
        if g.merchant >= .45:
            choices = [c for c in MERCHANT_CATEGORIES if c not in customer.favorite_categories]
            category = self.rng.choice(choices or MERCHANT_CATEGORIES)
        else:
            category = self.rng.choice(customer.favorite_categories)
        pool = [m for m in self.eco.merchants if m.category == category and (m.city == city or g.geographic < .45)]
        return self.rng.choice(pool or self.eco.merchants), category

    def _amount(self, customer, g):
        if g.amount >= .45:
            # Smooth range rather than a fixed multiplier: useful for fidelity.
            multiplier = 2.0 + 9.0 * g.amount + self.rng.uniform(-.5, .5)
            return round(max(10, customer.avg_amount * multiplier), 2)
        return round(max(10, self.rng.gauss(customer.avg_amount, customer.amount_std)), 2)

    def _timestamp(self, base, i, g):
        if g.temporal >= .45:
            hour = self.rng.choice([0, 1, 2, 3, 4, 5])
        else:
            hour = self.rng.randint(7, 22)
        ts = base.replace(hour=hour, minute=self.rng.randint(0, 59))
        if g.velocity >= .45:
            ts += timedelta(minutes=i * self.rng.randint(1, 5))
        return ts

    def _realism(self, customer, txns, g):
        score = 1.0
        for t in txns:
            if t.amount > customer.avg_amount * 15:
                score -= .20
            if t.city not in CITIES:
                score -= .20
        if len(txns) > 5:
            score -= .10
        return max(0.0, min(1.0, score))

    def generate_population(self, genomes, customers=None):
        customers = customers or self.eco.customers
        out = []
        for g in genomes:
            customer = self.rng.choice(customers)
            out.append(self.generate_campaign(g, customer)[0])
        return out
