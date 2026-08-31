# EVO-PAY Red Team

Standalone Red Team repository for EVO-PAY.

This repo intentionally contains **only the attack side** of the platform:
1. Synthetic payment ecosystem
2. Behavioral attack genomes
3. Campaign/trajectory generation
4. Evolutionary attack search
5. Optional Gemini threat discovery

It does **not** contain the Blue Team detector or the closed-loop integration.

## Architecture

```text
Optional Gemini
      |
      v
Threat hypothesis
      |
      v
AttackGenome
      |
      v
+----------------------+
| Red Team Evolution   |
|                      |
| mutate -> generate   |
| evaluate -> select   |
+----------+-----------+
           |
           v
Synthetic fraud campaigns
           |
           +--> campaigns.json
           +--> fraud_transactions.json
           +--> evolution_history.json
```

## Quick start

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run without Gemini:

```powershell
python run_red_team.py --generations 5 --population 20
```

Run tests:

```powershell
pytest
```

## Optional Gemini discovery

Copy:

```text
.env.example -> .env
```

and add:

```env
GEMINI_API_KEY=your_key
```

Then from Python:

```python
from genai.discover import discover, hypothesis_to_genome

hypotheses = discover(n=5)
genome = hypothesis_to_genome(hypotheses[0])
```

Gemini is used as a **threat ideation layer**, not as the transaction generator itself. The actual synthetic attack execution is deterministic Python logic, making experiments reproducible.

## Red Team objective

The standalone implementation uses a detector-agnostic proxy:

```text
fitness =
    0.45 * behavioral_realism
  + 0.25 * novelty
  + 0.30 * (1 - detectability_proxy)
```

When connected to Blue Team, replace the proxy scorer with an actual detector-aware scorer:

```text
fitness =
    attack_success
  + novelty
  + realism
  - detection_probability
```

The Red Team should optimize for **successful, novel, realistic, low-detectability trajectories**, not simply large transaction amounts.

## Safety boundary

All transactions are synthetic and exist only inside the sandbox. The project does not interact with payment networks, accounts, merchants, or real customer data.
