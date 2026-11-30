# Reflection Report

## Architecture

The system uses four smolagents `ToolCallingAgent`s on gpt-4o-mini (diagram: `workflow_diagram.md` / `.png`).

- **Orchestrator.** Reads the request, picks out the request date and delivery deadline, and calls the three workers in a fixed order. It then writes the customer reply. It has no database tools of its own, and its model runs with `parallel_tool_calls=False` so each step sees the previous worker's result.
- **Inventory agent.** Maps the customer's wording to exact catalog names (`check_inventory` → `get_all_inventory`) and checks whether stock covers each item (`check_stock_level` → `get_stock_level`). When stock is short it restocks (`reorder_stock` → `get_supplier_delivery_date`, `get_cash_balance`, `create_transaction`). A restock only happens if the supplier can deliver by the customer's deadline and there is enough cash. This is where impossible requests get rejected.
- **Quoting agent.** Looks up similar past quotes (`search_past_quotes` → `search_quote_history`) and prices the order (`calculate_quote`). The bulk discount is based on total units: 5% at 500+, 10% at 1,000+ and 15% at 5,000+.
- **Sales agent.** Records each sale (`fulfill_order` → `get_stock_level`, `create_transaction`) and runs an internal health check (`financial_summary` → `generate_financial_report`).

`init_database` and `generate_sample_inventory` build the database at the start of each run, so every starter helper is used.

**Why this design.** Each worker owns one kind of decision: stock, price or sale. Only the inventory agent writes `stock_orders`, and only the sales agent writes `sales`, so responsibilities don't overlap. The business rules sit in tools rather than prompts, because gpt-4o-mini follows a tool result more reliably than an instruction:
- delivery deadlines, cash checks and discount tiers;
- exact-name lookup that suggests the closest catalog names when there's no match;
- a price check in `fulfill_order` that only accepts a line total matching a valid discount tier.

Early test runs drove two fixes:
- **Order of steps.** Without `parallel_tool_calls=False`, the orchestrator sent the quoting and sales agents parallel tool calls, so sales were recorded before a quote existed.
- **Worker output format.** smolagents' default managed-agent report format buried the exact item names, so I replaced it with a compact per-item line format.

## Evaluation results (`test_results.csv`)

Starting cash was $45,059.70. Final cash was $45,081.65 and final inventory value $4,192.25.

**Rubric checks**
- **Cash changed on 18 of 20 requests.** Every request except 15 and 18 changed the balance.
- **At least one item was sold on 16 of 20 requests.** Every sale was checked against the `transactions` table. Full orders: 1 (3 items, $65.00), 5 (3 items, $121.50 with 10% off), 12 (3 items, $39.90), 20 (5,000 flyers + 2,000 posters, $2,337.50 with 15% off).
- **Requests 15 and 18 were fully rejected with a reason.** The other partial orders explained each missing item:
  - Request 14: A4 paper and poster paper "cannot be delivered in time".
  - Request 17: napkins and cups "supplier cannot deliver by the deadline".
  - Requests 2, 3, 16 and 20: items the company doesn't stock, such as balloons, A3 paper and tickets, marked "not carried".

**Strengths**
- **Name mapping works.** Varied customer wording lands on catalog items: "A4 glossy paper" became Glossy paper, "poster board" became Large poster paper (24x36 inches), "printer paper" became Standard copy paper.
- **Restocking follows the rules.** It buys only when stock is short and only when delivery beats the deadline. For example, request 3 restocked 9,828 sheets of A4 to fill a 10,000-sheet order, arriving 04-11 for a 04-15 deadline.
- **Replies explain discounts.** For example, request 2: "5% bulk discount for 800 units". No reply shows costs, cash, stock counts or internal errors.
- **The price check stops invented prices.** In request 6 it rejected 21 attempts to record sales at made-up prices.

**Weak spots**
- **Replies sometimes contradict the sales record.** Requests 4 and 6 tell the customer their order is confirmed, but the sales agent reported NOT FULFILLED and no sale exists in the database. In request 6 the sales agent got stuck passing quantity 1 for each item.
- **Wrong rejection reasons.** Request 18 says cardstock, copy paper and colored paper are "not carried", and request 15 says A4 paper is "not carried". The right reasons were that the inventory step failed (request 18) and the supplier lead time (request 15).
- **Wasted restock.** Request 19 bought 1,000 Cardstock it then told the customer it couldn't supply.
- **Inconsistent rationale.** Request 1 omits the "no discount under 500 units" note, and request 3 describes a per-item discount even though one order-level rate was applied.
- **No margin.** Sales are priced at the catalog price, which is also the restock cost. With discounts and the 100-unit restock buffer, total assets fell from about $50,060 to $49,274. Request 20 sold 5,000 flyers for $637.50 after paying $765.00 to restock them.

## Improvements

1. **Build the reply from the sales record.** Instead of letting the orchestrator paraphrase worker text, have it draft the reply only from the `SOLD` lines (or from that request's `transactions` rows). Code would fill in the confirmed items and totals, and the LLM would only write the wording. That removes the false confirmations in requests 4 and 6. Passing structured JSON between agents instead of free text would also stop the quantity drift seen in request 6.
2. **Add a margin to pricing.** Separate supplier cost from the selling price, for example list price = cost × 1.4. Give each item a minimum price floor so bulk discounts can't push a sale below cost. Size restocks from `min_stock_level` rather than a flat 100 units. Together these would turn sales like request 20 into profit.
3. **Check feasibility before restocking.** Run the deadline check for every item before buying anything. That would avoid wasted purchases like request 19, and the customer would get one consistent reason (for example "lead time is 7 days for orders over 1,000 units") instead of "not carried".
