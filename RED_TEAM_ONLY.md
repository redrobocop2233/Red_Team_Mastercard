# Red Team Scope

## What this repository owns

### Identify
- Emerging behavioral attack families
- Cross-dimensional combinations
- Novelty hypotheses
- Genome seeds

### Generate
- Synthetic customers/accounts/merchants
- Attack campaigns
- Multi-transaction trajectories
- Behavioral primitives
- Attack genomes

### Evolve
- Selection
- Mutation
- Diversity measurement
- Fitness optimization
- Generation history

## Integration contract with Blue Team

Blue Team only needs to provide a scoring function over generated synthetic transactions/campaigns.

Conceptually:

```python
risk = blue_detector.score(campaign.transactions)
attack_success = 1 - risk

fitness = (
    0.50 * attack_success
    + 0.25 * campaign.novelty
    + 0.25 * campaign.realism
)
```

The Red Team should not import Blue Team internals. Keep the boundary at a scorer/API so either side can evolve independently.
