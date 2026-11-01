# Moneyball AI — finding undervalued footballers

Work in progress: Assignment 5 (AI Football Intelligence), Cognitive Technologies and Decision Support Systems.

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -e ".[api,dev]"
python scripts/download_data.py      # open Transfermarkt data (dcaribou/transfermarkt-datasets, CC0)
python -m scout.pipeline             # database, on-pitch goals, data-quality audit, snapshots
python -m pytest                     # includes a leakage test
```
