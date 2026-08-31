
from __future__ import annotations

import random
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta

MERCHANT_CATEGORIES = [
    "grocery", "electronics", "dining", "fuel", "travel",
    "clothing", "pharmacy", "entertainment", "utilities",
    "online_marketplace",
]
CITIES = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Kochi",
]
DEVICE_TYPES = ["android", "ios", "web", "tablet"]
CHANNELS = ["card", "upi", "wallet", "bank_transfer"]

def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"

@dataclass
class Customer:
    customer_id: str
    home_city: str
    account_ids: list[str]
    favorite_categories: list[str]
    avg_amount: float
    amount_std: float

@dataclass
class Account:
    account_id: str
    customer_id: str
    device_ids: list[str]

@dataclass
class Merchant:
    merchant_id: str
    city: str
    category: str

@dataclass
class Transaction:
    transaction_id: str
    customer_id: str
    account_id: str
    device_id: str
    merchant_id: str
    amount: float
    timestamp: str
    city: str
    category: str
    channel: str
    label: int = 0

class PaymentEcosystem:
    """Small deterministic synthetic payment environment for Red Team experiments."""

    def __init__(self, num_customers=200, num_merchants=60, num_days=90, seed=7):
        self.num_days = num_days
        self.rng = random.Random(seed)
        self.customers: list[Customer] = []
        self.accounts: list[Account] = []
        self.merchants: list[Merchant] = []
        self.transactions: list[Transaction] = []
        self._build_customers(num_customers)
        self._build_merchants(num_merchants)

    def _build_customers(self, n):
        for _ in range(n):
            cid = new_id("cust")
            home = self.rng.choice(CITIES)
            cats = self.rng.sample(MERCHANT_CATEGORIES, k=self.rng.randint(2, 5))
            avg = self.rng.uniform(300, 3500)
            std = max(30, avg * self.rng.uniform(.15, .45))
            account_ids = []
            for _ in range(self.rng.randint(1, 2)):
                aid = new_id("acct")
                account_ids.append(aid)
                devices = [new_id("dev") for _ in range(self.rng.randint(1, 2))]
                self.accounts.append(Account(aid, cid, devices))
            self.customers.append(Customer(cid, home, account_ids, cats, avg, std))

    def _build_merchants(self, n):
        for _ in range(n):
            self.merchants.append(
                Merchant(
                    new_id("merch"),
                    self.rng.choice(CITIES),
                    self.rng.choice(MERCHANT_CATEGORIES),
                )
            )

    def generate_transactions(self, per_customer=15):
        start = datetime(2026, 4, 1)
        for customer in self.customers:
            account = self.rng.choice(
                [a for a in self.accounts if a.customer_id == customer.customer_id]
            )
            for _ in range(per_customer):
                category = self.rng.choice(customer.favorite_categories)
                pool = [m for m in self.merchants if m.category == category]
                merchant = self.rng.choice(pool or self.merchants)
                ts = start + timedelta(
                    days=self.rng.randint(0, self.num_days - 1),
                    hours=self.rng.randint(7, 22),
                    minutes=self.rng.randint(0, 59),
                )
                amount = round(max(10, self.rng.gauss(customer.avg_amount, customer.amount_std)), 2)
                self.transactions.append(Transaction(
                    new_id("txn"), customer.customer_id, account.account_id,
                    self.rng.choice(account.device_ids), merchant.merchant_id,
                    amount, ts.isoformat(), customer.home_city, category,
                    self.rng.choice(CHANNELS), 0
                ))
        return self.transactions
