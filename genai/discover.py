
from dataclasses import dataclass
from .client import GeminiClient
from red_team.genome import AttackGenome
from red_team.ecosystem import new_id

SYSTEM = """You are the threat-intelligence component of a synthetic payment
fraud red team. Produce defensive research hypotheses only. Do not provide
instructions for real-world fraud. Focus on behavioral patterns that can be
simulated in a sandbox. Return JSON only."""

def discover(n=5, weak_dimensions=None, known_families=None):
    client = GeminiClient()
    prompt = {
        "task": "Find novel payment-fraud behavior patterns suitable for synthetic simulation.",
        "count": n,
        "known_families": known_families or [],
        "weak_dimensions": weak_dimensions or [],
        "required_fields": [
            "name", "family", "rationale", "simulatable",
            "dimensions", "risk_level"
        ],
    }
    data = client.json(SYSTEM, str(prompt))
    return data

def hypothesis_to_genome(h):
    dims = h.get("dimensions", {})
    return AttackGenome(
        genome_id=new_id("genome"),
        amount=float(dims.get("amount", 0)),
        temporal=float(dims.get("temporal", 0)),
        device=float(dims.get("device", 0)),
        geographic=float(dims.get("geographic", 0)),
        merchant=float(dims.get("merchant", 0)),
        velocity=float(dims.get("velocity", 0)),
        coordination=float(dims.get("coordination", 0)),
    ).clamp()
