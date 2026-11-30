# Workflow Diagram

Four smolagents `ToolCallingAgent`s: one orchestrator and three workers, called in order. Solid arrows are delegation (request → reply); dotted arrows are database reads and writes. Each tool box shows its purpose and, in italics, the starter helper(s) it uses.

```mermaid
flowchart TB
    C([Customer request + request date]) --> O
    O["Orchestrator<br/>reads items, request date and deadline,<br/>delegates one agent at a time,<br/>writes the customer reply"]
    O <-->|"1 - sends: items, quantities, date, deadline<br/>gets: exact name, qty, AVAILABLE / UNAVAILABLE + reason"| INV
    O <-->|"2 - sends: available items<br/>gets: line totals, discount, total"| Q
    O <-->|"3 - sends: items + quoted line totals, date<br/>gets: SOLD / NOT FULFILLED per item"| S
    O --> R([Customer reply: confirmed items, prices,<br/>discount rationale, total, reasons for anything not supplied])

    subgraph INV[Inventory Agent - stock checks and restocking]
        T1["check_inventory<br/>map wording to exact catalog names, stock per item<br/><i>get_all_inventory</i>"]
        T2["check_stock_level<br/>does stock cover the requested quantity<br/><i>get_stock_level</i>"]
        T3["reorder_stock<br/>buy shortfall + 100 if the supplier arrives<br/>by the deadline and cash allows<br/><i>get_stock_level, get_supplier_delivery_date,<br/>get_cash_balance, create_transaction</i>"]
    end

    subgraph Q[Quoting Agent - pricing and discounts]
        T4["search_past_quotes<br/>similar past quotes for reference<br/><i>search_quote_history</i>"]
        T5["calculate_quote<br/>list price x quantity, bulk discount on total units<br/>5% at 500+, 10% at 1000+, 15% at 5000+"]
    end

    subgraph S[Sales Agent - sales finalization]
        T6["fulfill_order<br/>check price matches a valid quote and stock covers it,<br/>then record the sale<br/><i>get_stock_level, create_transaction</i>"]
        T7["financial_summary<br/>internal health check: cash, inventory value, top sellers<br/><i>generate_financial_report</i>"]
    end

    DB[("SQLite northfield_paper.db<br/>transactions, inventory, quotes, quote_requests<br/>built by init_database + generate_sample_inventory")]
    T1 -.->|reads| DB
    T2 -.->|reads| DB
    T3 -.->|writes stock_orders| DB
    T4 -.->|reads| DB
    T6 -.->|writes sales| DB
    T7 -.->|reads| DB
```
