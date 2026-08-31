
from red_team.ecosystem import PaymentEcosystem
from red_team.attacker import RedTeam
from red_team.genome import AttackGenome

def test_campaign_generation():
    eco = PaymentEcosystem(10, 10, 30, seed=1)
    eco.generate_transactions()
    red = RedTeam(eco, seed=1)
    genome = AttackGenome("test", amount=.8, geographic=.9, velocity=.8)
    campaign, txns = red.generate_campaign(genome)
    assert campaign.fitness >= 0
    assert len(txns) >= 1
    assert all(t.label == 1 for t in txns)

def test_genome_clamp():
    g = AttackGenome("x", amount=4, device=-2).clamp()
    assert g.amount == 1
    assert g.device == 0
