# Northfield Paper Works: Multi-Agent System

A smolagents multi-agent system that handles paper-supply quote requests: it checks inventory, restocks from the supplier, prices orders with bulk discounts and records sales in a SQLite database.

## Setup

Requires Python 3.11-3.13.

```bash
cd starter
uv venv -p 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env   # then set OPENAI_API_KEY and OPENAI_BASE_URL
```

## Run

```bash
cd starter
python project_starter.py
```

This rebuilds `northfield_paper.db`, runs every request in `quote_requests_sample.csv` through the agents and writes `test_results.csv`.

## Deliverables (in `starter/`)

- `project_starter.py`: implementation
- `workflow_diagram.md` / `workflow_diagram.png`: agent workflow diagram
- `reflection_report.md`: architecture, evaluation and improvements
- `test_results.csv`: evaluation output
