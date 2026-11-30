# Northfield Paper Works Multi-Agent System Project

Starter code for designing, building and testing a multi-agent system that supports core business operations at a fictional paper company.

## Project Context

The company needs a modular **multi-agent system** to automate:

- **Inventory checks** and restocking decisions
- **Quote generation** for incoming sales inquiries
- **Order fulfillment** including supplier logistics and transactions

The solution uses a maximum of **5 agents** and processes inputs and outputs entirely via **text-based communication**, using one of `smolagents`, `pydantic-ai` or `npcsh` together with `sqlite3`, `pandas` and LLM prompt engineering.

## What's Included

- `project_starter.py`: the main script containing the agent system
- `quotes.csv`: historical quote data used for reference by the quoting agent
- `quote_requests.csv`: past customer requests used to build quoting logic
- `quote_requests_sample.csv`: simulated test cases used to evaluate the system

## Local Setup

1. Install dependencies (Python 3.11-3.13):

   `pip install -r requirements.txt`

2. Create a `.env` file from `.env.example` and set:

   ```
   OPENAI_API_KEY=<your-openai-key>
   OPENAI_BASE_URL=<your-openai-base-url>
   ```

## How to Run

Run `python project_starter.py`. The `run_test_scenarios()` function at the bottom of the script:

1. Simulates a series of customer requests.
2. Has the agents coordinate inventory checks, quotes and order processing for each one.

Output includes:

- Agent responses
- Cash and inventory updates
- Final financial report
- A `test_results.csv` file with all interaction results

## Tips

- Sketch a **flow diagram** to visualize agent responsibilities and interactions.
- Test individual agent tools before full orchestration.
- Always include **dates** in customer requests when passing data between agents.
- Ensure every quote includes **bulk discounts** and uses past data when available.
- Use the **exact item names** from the database to avoid transaction failures.

## Deliverables

1. `project_starter.py` with all agent logic
2. A **workflow diagram** describing the agent architecture and data flow
3. A report explaining how the system works
4. Outputs from the test run (`test_results.csv`)
