# Workflow Diagram

Four smolagents `ToolCallingAgent`s: one orchestrator and three workers, called in order. The workers share a request-scoped order ledger: each requested line is registered once, keeping the customer's wording, quantity and unit, and later tools refer to it by line number. The customer reply is built in code from the ledger and the sale rows recorded for the request. Solid arrows are delegation (request → reply); dotted arrows are reads and writes. Each tool box shows its purpose and, in italics, the starter helper(s) it uses.

```mermaid
flowchart TB
    C([Customer request + request date]) --> O
    O["Orchestrator<br/>reads the request date and deadline,<br/>delegates one agent at a time;<br/>final-answer check: cannot finish while<br/>any line is SHORT, AVAILABLE or QUOTED"]
    O <-->|"1 - sends: every requested line as written, date, deadline<br/>gets: line status AVAILABLE / UNAVAILABLE + reason"| INV
    O <-->|"2 - asks to price available lines<br/>gets: line totals, discount, total"| Q
    O <-->|"3 - asks to finalize quoted lines<br/>gets: SOLD / NOT FULFILLED per line"| S

    subgraph INV[Inventory Agent - line registration, stock, restocking]
        T1["check_inventory<br/>exact catalog names and stock<br/><i>get_all_inventory</i>"]
        T2["check_stock_level<br/>register a line: wording, quantity, unit;<br/>convert reams (1 ream = 500 sheets);<br/>reject a different product type; check stock<br/><i>get_stock_level</i>"]
        T3["reorder_stock(line)<br/>buy shortfall + reorder level if the supplier<br/>arrives by the deadline and cash allows<br/><i>get_stock_level, get_supplier_delivery_date,<br/>get_cash_balance, create_transaction</i>"]
    end

    subgraph Q[Quoting Agent - pricing and discounts]
        T4["search_past_quotes<br/>similar past quotes for reference<br/><i>search_quote_history</i>"]
        T5["calculate_quote<br/>price all available lines, one bulk discount on total units<br/>5% at 500+, 10% at 1000+, 15% at 5000+"]
    end

    subgraph S[Sales Agent - sales finalization]
        T6["fulfill_order<br/>sell each quoted line at its quoted price<br/>if stock covers it<br/><i>get_stock_level, create_transaction</i>"]
        T7["financial_summary<br/>internal health check: cash, inventory value, top sellers<br/><i>generate_financial_report</i>"]
    end

    L[["Order ledger (per request)<br/>line, wording, quantity, unit, catalog item,<br/>sheets/units, status, reason, quoted price"]]
    T2 -.->|writes lines| L
    T3 -.->|updates status| L
    T5 -.->|writes prices| L
    T6 -.->|updates SOLD / FAILED| L

    DB[("SQLite northfield_paper.db<br/>transactions, inventory, quotes, quote_requests<br/>built by init_database + generate_sample_inventory")]
    T1 -.->|reads| DB
    T2 -.->|reads| DB
    T3 -.->|writes stock_orders| DB
    T4 -.->|reads| DB
    T6 -.->|writes sales| DB
    T7 -.->|reads| DB

    R["compose_customer_reply (code)<br/>confirms only lines matched to sale rows recorded<br/>for this request; specific reason for every other line"]
    L -.-> R
    DB -.->|sale rows for this request| R
    O -->|after delegation| R
    R --> OUT([Customer reply: confirmed lines with unit conversion,<br/>prices, discount rationale, total; reasons for lines not supplied])
```
