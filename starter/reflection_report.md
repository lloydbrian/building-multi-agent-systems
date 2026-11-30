# Reflection Report

## Architecture

The system uses four smolagents `ToolCallingAgent`s on gpt-4o-mini (diagram: `workflow_diagram.md` / `.png`).

- **Orchestrator.** Reads the request date and delivery deadline and delegates to three workers, one at a time, on a model with `parallel_tool_calls=False`. A smolagents `final_answer_checks` rule stops it from finishing while any order line is still SHORT, AVAILABLE or QUOTED.
- **Inventory agent.** Gets the exact catalog names from `check_inventory` (→ `get_all_inventory`). For each requested line it calls `check_stock_level` (→ `get_stock_level`). That registers the line once, with the customer's own wording, quantity and unit, converts reams to sheets (1 ream = 500 sheets), rejects a catalog item of a different product type, and checks stock. `reorder_stock` (→ `get_supplier_delivery_date`, `get_cash_balance`, `create_transaction`) restocks a short line only if the supplier can deliver by the customer's deadline and there is enough cash.
- **Quoting agent.** `search_past_quotes` (→ `search_quote_history`) gives reference quotes. `calculate_quote` prices every available line with one bulk discount based on total units: 5% at 500+, 10% at 1,000+ and 15% at 5,000+.
- **Sales agent.** `fulfill_order` (→ `get_stock_level`, `create_transaction`) sells each quoted line at its quoted price. `financial_summary` (→ `generate_financial_report`) is an internal health check.

`init_database` and `generate_sample_inventory` build the database at the start of each run, so every starter helper is used.

**Why this design.** Each worker owns one decision: stock, price or sale. Only the inventory agent writes `stock_orders`, and only the sales agent writes `sales`. The first version passed item names, quantities and prices between agents as free text. That is where the reviewed errors came from:
- a cardstock line was sold as colored paper;
- 500 reams were priced as 500 sheets;
- two replies confirmed orders that never sold.

The redesign fixes each of these in code rather than in prompts:
1. **Order ledger per request.** Each line is registered once and later tools refer to it by line number, so the product, quantity and unit can't drift between agents. A retry using shorter wording, such as "Colored paper" for "A5 colored paper", merges into the original line and is still judged against the customer's wording.
2. **Product and unit rules.** A product word in the request (cardstock, glossy, envelope, ...) must appear in the catalog item, and A3/A5 sizes aren't sold as A4. Reams are converted at 500 sheets. Packets and boxes of unknown size get a request for clarification. Declining a product type the catalog does carry needs an explicit decline.
3. **Reply from recorded sales.** `compose_customer_reply` confirms only lines matched to sale rows written during that request (same item, units and price). It gives a specific reason for every other line: not carried, no exact match (no substitution without approval), supplier can't meet the deadline, or pack size needed. It doesn't rely on IDs returned by `create_transaction`, because that helper reads `last_insert_rowid()` on a new connection and returned the wrong rows in testing. Replies never show costs, cash, stock counts or errors.

## Evaluation results (`test_results.csv`)

All 20 requests ran with no errors. Starting cash was $45,059.70; final cash was $43,724.10 and final inventory value $3,968.40.

**Rubric checks**
- **Cash changed on 17 of 20 requests.** The exceptions are requests 15 and 18 (nothing sold) and request 4, where a $12.50 restock exactly offset a $12.50 sale.
- **Confirmed sales on 18 of 20 requests.** Every confirmed line matches one of the 35 sale rows in the database.
- **Requests 15 and 18 were fully declined with reasons.** Partial orders explain each missing line. For example, request 17 says napkins and cups can't be delivered before the 04-15 deadline, and request 2 says balloons are not carried.

**The four requests from the review**
- **Request 3:** "500 reams of printer paper = 250,000 sheets at 500 sheets per ream", sold as Standard copy paper for $8,500.00 at 15% off. Stock check, restock, quote and sale all used 250,000 sheets. A3 paper is declined.
- **Request 4:** only the 250 sheets of A4 paper that actually sold are confirmed ($12.50). "Recycled cardstock" is declined because no catalog item is both recycled and cardstock, and the reply says the company won't substitute without approval.
- **Request 6:** all three lines sold and are confirmed (total $96.30). Each matches a sale row.
- **Request 12:** "colorful cardstock" is sold as Cardstock ($28.50), not Colored paper.

**Strengths**
- **Product matching holds.** Varied wording maps to the right product type: "poster boards (24" x 36")" became Large poster paper, and "white printer paper" became Standard copy paper. Different products are refused rather than substituted: A5 colored paper (request 8) and recycled kraft envelopes (request 9).
- **Feasibility comes from the supplier rules.** Large rush orders are declined by actual lead time. For example, 5,000 sheets of A4 for a 6-day window in request 14 is refused because the supplier needs 7 days for orders over 1,000.
- **Discounts are explained.** Every reply states the rate and the rule, or that orders under 500 units pay list price.

**Weak spots**
- **Generous matches.** Some matches are reasonable but loose: "colored paper" became Bright-colored paper (request 1), and "cardstock" became 100 lb cover stock (request 13) or 250 gsm cardstock (requests 6, 7, 10, 14), which cost more than standard Cardstock.
- **Duplicated wording.** In request 5 the agent put the quantity into the item wording, so the reply reads "500 sheets of 500 sheets of 8.5"x11" colored paper". The quantities and prices are correct.
- **No margin.** Sale prices equal restock cost, so restocking for a discounted sale loses money. Request 3 bought 250,100 sheets of copy paper for $10,004 to fill an $8,500 sale. Total assets fell from about $50,060 to $47,693.
- **Prompt compliance still matters.** The completion check had to push the orchestrator to finish pending lines 5 times. The checks catch the mistakes, but each one costs extra calls.

## Improvements

1. **Add a margin to pricing.** Separate supplier cost from selling price (for example, list price = cost × 1.4) and set a minimum price floor so discounts can't push a sale below cost. Size restocks to the order instead of buying the full shortfall plus reorder level for one-off bulk orders.
2. **Parse the request into structured lines first.** Use a typed schema (description, quantity, unit) before the inventory agent runs, and prefer the cheapest catalog item that matches. That would remove the wording duplication in request 5 and the more expensive cardstock picks, and cut the retries the completion check now catches.
3. **Offer substitutes for approval.** When a line is declined for lacking an exact match (e.g. recycled cardstock), include the closest catalog option and its price as a suggestion the customer can approve, rather than only declining.
