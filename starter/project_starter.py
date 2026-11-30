import pandas as pd
import numpy as np
import os
import time
import dotenv
import ast
from sqlalchemy.sql import text
from datetime import datetime, timedelta
from typing import Dict, List, Union
from sqlalchemy import create_engine, Engine

# Create an SQLite database
db_engine = create_engine("sqlite:///northfield_paper.db")

# List containing the different kinds of papers 
paper_supplies = [
    # Paper Types (priced per sheet unless specified)
    {"item_name": "A4 paper",                         "category": "paper",        "unit_price": 0.05},
    {"item_name": "Letter-sized paper",              "category": "paper",        "unit_price": 0.06},
    {"item_name": "Cardstock",                        "category": "paper",        "unit_price": 0.15},
    {"item_name": "Colored paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Glossy paper",                     "category": "paper",        "unit_price": 0.20},
    {"item_name": "Matte paper",                      "category": "paper",        "unit_price": 0.18},
    {"item_name": "Recycled paper",                   "category": "paper",        "unit_price": 0.08},
    {"item_name": "Eco-friendly paper",               "category": "paper",        "unit_price": 0.12},
    {"item_name": "Poster paper",                     "category": "paper",        "unit_price": 0.25},
    {"item_name": "Banner paper",                     "category": "paper",        "unit_price": 0.30},
    {"item_name": "Kraft paper",                      "category": "paper",        "unit_price": 0.10},
    {"item_name": "Construction paper",               "category": "paper",        "unit_price": 0.07},
    {"item_name": "Wrapping paper",                   "category": "paper",        "unit_price": 0.15},
    {"item_name": "Glitter paper",                    "category": "paper",        "unit_price": 0.22},
    {"item_name": "Decorative paper",                 "category": "paper",        "unit_price": 0.18},
    {"item_name": "Letterhead paper",                 "category": "paper",        "unit_price": 0.12},
    {"item_name": "Legal-size paper",                 "category": "paper",        "unit_price": 0.08},
    {"item_name": "Crepe paper",                      "category": "paper",        "unit_price": 0.05},
    {"item_name": "Photo paper",                      "category": "paper",        "unit_price": 0.25},
    {"item_name": "Uncoated paper",                   "category": "paper",        "unit_price": 0.06},
    {"item_name": "Butcher paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Heavyweight paper",                "category": "paper",        "unit_price": 0.20},
    {"item_name": "Standard copy paper",              "category": "paper",        "unit_price": 0.04},
    {"item_name": "Bright-colored paper",             "category": "paper",        "unit_price": 0.12},
    {"item_name": "Patterned paper",                  "category": "paper",        "unit_price": 0.15},

    # Product Types (priced per unit)
    {"item_name": "Paper plates",                     "category": "product",      "unit_price": 0.10},  # per plate
    {"item_name": "Paper cups",                       "category": "product",      "unit_price": 0.08},  # per cup
    {"item_name": "Paper napkins",                    "category": "product",      "unit_price": 0.02},  # per napkin
    {"item_name": "Disposable cups",                  "category": "product",      "unit_price": 0.10},  # per cup
    {"item_name": "Table covers",                     "category": "product",      "unit_price": 1.50},  # per cover
    {"item_name": "Envelopes",                        "category": "product",      "unit_price": 0.05},  # per envelope
    {"item_name": "Sticky notes",                     "category": "product",      "unit_price": 0.03},  # per sheet
    {"item_name": "Notepads",                         "category": "product",      "unit_price": 2.00},  # per pad
    {"item_name": "Invitation cards",                 "category": "product",      "unit_price": 0.50},  # per card
    {"item_name": "Flyers",                           "category": "product",      "unit_price": 0.15},  # per flyer
    {"item_name": "Party streamers",                  "category": "product",      "unit_price": 0.05},  # per roll
    {"item_name": "Decorative adhesive tape (washi tape)", "category": "product", "unit_price": 0.20},  # per roll
    {"item_name": "Paper party bags",                 "category": "product",      "unit_price": 0.25},  # per bag
    {"item_name": "Name tags with lanyards",          "category": "product",      "unit_price": 0.75},  # per tag
    {"item_name": "Presentation folders",             "category": "product",      "unit_price": 0.50},  # per folder

    # Large-format items (priced per unit)
    {"item_name": "Large poster paper (24x36 inches)", "category": "large_format", "unit_price": 1.00},
    {"item_name": "Rolls of banner paper (36-inch width)", "category": "large_format", "unit_price": 2.50},

    # Specialty papers
    {"item_name": "100 lb cover stock",               "category": "specialty",    "unit_price": 0.50},
    {"item_name": "80 lb text paper",                 "category": "specialty",    "unit_price": 0.40},
    {"item_name": "250 gsm cardstock",                "category": "specialty",    "unit_price": 0.30},
    {"item_name": "220 gsm poster paper",             "category": "specialty",    "unit_price": 0.35},
]

# Given below are some utility functions you can use to implement your multi-agent system

def generate_sample_inventory(paper_supplies: list, coverage: float = 0.4, seed: int = 137) -> pd.DataFrame:
    """
    Generate inventory for exactly a specified percentage of items from the full paper supply list.

    This function randomly selects exactly `coverage` × N items from the `paper_supplies` list,
    and assigns each selected item:
    - a random stock quantity between 200 and 800,
    - a minimum stock level between 50 and 150.

    The random seed ensures reproducibility of selection and stock levels.

    Args:
        paper_supplies (list): A list of dictionaries, each representing a paper item with
                               keys 'item_name', 'category', and 'unit_price'.
        coverage (float, optional): Fraction of items to include in the inventory (default is 0.4, or 40%).
        seed (int, optional): Random seed for reproducibility (default is 137).

    Returns:
        pd.DataFrame: A DataFrame with the selected items and assigned inventory values, including:
                      - item_name
                      - category
                      - unit_price
                      - current_stock
                      - min_stock_level
    """
    # Ensure reproducible random output
    np.random.seed(seed)

    # Calculate number of items to include based on coverage
    num_items = int(len(paper_supplies) * coverage)

    # Randomly select item indices without replacement
    selected_indices = np.random.choice(
        range(len(paper_supplies)),
        size=num_items,
        replace=False
    )

    # Extract selected items from paper_supplies list
    selected_items = [paper_supplies[i] for i in selected_indices]

    # Construct inventory records
    inventory = []
    for item in selected_items:
        inventory.append({
            "item_name": item["item_name"],
            "category": item["category"],
            "unit_price": item["unit_price"],
            "current_stock": np.random.randint(200, 800),  # Realistic stock range
            "min_stock_level": np.random.randint(50, 150)  # Reasonable threshold for reordering
        })

    # Return inventory as a pandas DataFrame
    return pd.DataFrame(inventory)

def init_database(db_engine: Engine, seed: int = 137) -> Engine:    
    """
    Set up the Northfield Paper Works database with all required tables and initial records.

    This function performs the following tasks:
    - Creates the 'transactions' table for logging stock orders and sales
    - Loads customer inquiries from 'quote_requests.csv' into a 'quote_requests' table
    - Loads previous quotes from 'quotes.csv' into a 'quotes' table, extracting useful metadata
    - Generates a random subset of paper inventory using `generate_sample_inventory`
    - Inserts initial financial records including available cash and starting stock levels

    Args:
        db_engine (Engine): A SQLAlchemy engine connected to the SQLite database.
        seed (int, optional): A random seed used to control reproducibility of inventory stock levels.
                              Default is 137.

    Returns:
        Engine: The same SQLAlchemy engine, after initializing all necessary tables and records.

    Raises:
        Exception: If an error occurs during setup, the exception is printed and raised.
    """
    try:
        # ----------------------------
        # 1. Create an empty 'transactions' table schema
        # ----------------------------
        transactions_schema = pd.DataFrame({
            "id": [],
            "item_name": [],
            "transaction_type": [],  # 'stock_orders' or 'sales'
            "units": [],             # Quantity involved
            "price": [],             # Total price for the transaction
            "transaction_date": [],  # ISO-formatted date
        })
        transactions_schema.to_sql("transactions", db_engine, if_exists="replace", index=False)

        # Set a consistent starting date
        initial_date = datetime(2025, 1, 1).isoformat()

        # ----------------------------
        # 2. Load and initialize 'quote_requests' table
        # ----------------------------
        quote_requests_df = pd.read_csv("quote_requests.csv")
        quote_requests_df["id"] = range(1, len(quote_requests_df) + 1)
        quote_requests_df.to_sql("quote_requests", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 3. Load and transform 'quotes' table
        # ----------------------------
        quotes_df = pd.read_csv("quotes.csv")
        quotes_df["request_id"] = range(1, len(quotes_df) + 1)
        quotes_df["order_date"] = initial_date

        # Unpack metadata fields (job_type, order_size, event_type) if present
        if "request_metadata" in quotes_df.columns:
            quotes_df["request_metadata"] = quotes_df["request_metadata"].apply(
                lambda x: ast.literal_eval(x) if isinstance(x, str) else x
            )
            quotes_df["job_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("job_type", ""))
            quotes_df["order_size"] = quotes_df["request_metadata"].apply(lambda x: x.get("order_size", ""))
            quotes_df["event_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("event_type", ""))

        # Retain only relevant columns
        quotes_df = quotes_df[[
            "request_id",
            "total_amount",
            "quote_explanation",
            "order_date",
            "job_type",
            "order_size",
            "event_type"
        ]]
        quotes_df.to_sql("quotes", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 4. Generate inventory and seed stock
        # ----------------------------
        inventory_df = generate_sample_inventory(paper_supplies, seed=seed)

        # Seed initial transactions
        initial_transactions = []

        # Add a starting cash balance via a dummy sales transaction
        initial_transactions.append({
            "item_name": None,
            "transaction_type": "sales",
            "units": None,
            "price": 50000.0,
            "transaction_date": initial_date,
        })

        # Add one stock order transaction per inventory item
        for _, item in inventory_df.iterrows():
            initial_transactions.append({
                "item_name": item["item_name"],
                "transaction_type": "stock_orders",
                "units": item["current_stock"],
                "price": item["current_stock"] * item["unit_price"],
                "transaction_date": initial_date,
            })

        # Commit transactions to database
        pd.DataFrame(initial_transactions).to_sql("transactions", db_engine, if_exists="append", index=False)

        # Save the inventory reference table
        inventory_df.to_sql("inventory", db_engine, if_exists="replace", index=False)

        return db_engine

    except Exception as e:
        print(f"Error initializing database: {e}")
        raise

def create_transaction(
    item_name: str,
    transaction_type: str,
    quantity: int,
    price: float,
    date: Union[str, datetime],
) -> int:
    """
    This function records a transaction of type 'stock_orders' or 'sales' with a specified
    item name, quantity, total price, and transaction date into the 'transactions' table of the database.

    Args:
        item_name (str): The name of the item involved in the transaction.
        transaction_type (str): Either 'stock_orders' or 'sales'.
        quantity (int): Number of units involved in the transaction.
        price (float): Total price of the transaction.
        date (str or datetime): Date of the transaction in ISO 8601 format.

    Returns:
        int: The ID of the newly inserted transaction.

    Raises:
        ValueError: If `transaction_type` is not 'stock_orders' or 'sales'.
        Exception: For other database or execution errors.
    """
    try:
        # Convert datetime to ISO string if necessary
        date_str = date.isoformat() if isinstance(date, datetime) else date

        # Validate transaction type
        if transaction_type not in {"stock_orders", "sales"}:
            raise ValueError("Transaction type must be 'stock_orders' or 'sales'")

        # Prepare transaction record as a single-row DataFrame
        transaction = pd.DataFrame([{
            "item_name": item_name,
            "transaction_type": transaction_type,
            "units": quantity,
            "price": price,
            "transaction_date": date_str,
        }])

        # Insert the record into the database
        transaction.to_sql("transactions", db_engine, if_exists="append", index=False)

        # Fetch and return the ID of the inserted row
        result = pd.read_sql("SELECT last_insert_rowid() as id", db_engine)
        return int(result.iloc[0]["id"])

    except Exception as e:
        print(f"Error creating transaction: {e}")
        raise

def get_all_inventory(as_of_date: str) -> Dict[str, int]:
    """
    Retrieve a snapshot of available inventory as of a specific date.

    This function calculates the net quantity of each item by summing 
    all stock orders and subtracting all sales up to and including the given date.

    Only items with positive stock are included in the result.

    Args:
        as_of_date (str): ISO-formatted date string (YYYY-MM-DD) representing the inventory cutoff.

    Returns:
        Dict[str, int]: A dictionary mapping item names to their current stock levels.
    """
    # SQL query to compute stock levels per item as of the given date
    query = """
        SELECT
            item_name,
            SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END) as stock
        FROM transactions
        WHERE item_name IS NOT NULL
        AND transaction_date <= :as_of_date
        GROUP BY item_name
        HAVING stock > 0
    """

    # Execute the query with the date parameter
    result = pd.read_sql(query, db_engine, params={"as_of_date": as_of_date})

    # Convert the result into a dictionary {item_name: stock}
    return dict(zip(result["item_name"], result["stock"]))

def get_stock_level(item_name: str, as_of_date: Union[str, datetime]) -> pd.DataFrame:
    """
    Retrieve the stock level of a specific item as of a given date.

    This function calculates the net stock by summing all 'stock_orders' and 
    subtracting all 'sales' transactions for the specified item up to the given date.

    Args:
        item_name (str): The name of the item to look up.
        as_of_date (str or datetime): The cutoff date (inclusive) for calculating stock.

    Returns:
        pd.DataFrame: A single-row DataFrame with columns 'item_name' and 'current_stock'.
    """
    # Convert date to ISO string format if it's a datetime object
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # SQL query to compute net stock level for the item
    stock_query = """
        SELECT
            item_name,
            COALESCE(SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END), 0) AS current_stock
        FROM transactions
        WHERE item_name = :item_name
        AND transaction_date <= :as_of_date
    """

    # Execute query and return result as a DataFrame
    return pd.read_sql(
        stock_query,
        db_engine,
        params={"item_name": item_name, "as_of_date": as_of_date},
    )

def get_supplier_delivery_date(input_date_str: str, quantity: int) -> str:
    """
    Estimate the supplier delivery date based on the requested order quantity and a starting date.

    Delivery lead time increases with order size:
        - ≤10 units: same day
        - 11–100 units: 1 day
        - 101–1000 units: 4 days
        - >1000 units: 7 days

    Args:
        input_date_str (str): The starting date in ISO format (YYYY-MM-DD).
        quantity (int): The number of units in the order.

    Returns:
        str: Estimated delivery date in ISO format (YYYY-MM-DD).
    """
    # Debug log (comment out in production if needed)
    print(f"FUNC (get_supplier_delivery_date): Calculating for qty {quantity} from date string '{input_date_str}'")

    # Attempt to parse the input date
    try:
        input_date_dt = datetime.fromisoformat(input_date_str.split("T")[0])
    except (ValueError, TypeError):
        # Fallback to current date on format error
        print(f"WARN (get_supplier_delivery_date): Invalid date format '{input_date_str}', using today as base.")
        input_date_dt = datetime.now()

    # Determine delivery delay based on quantity
    if quantity <= 10:
        days = 0
    elif quantity <= 100:
        days = 1
    elif quantity <= 1000:
        days = 4
    else:
        days = 7

    # Add delivery days to the starting date
    delivery_date_dt = input_date_dt + timedelta(days=days)

    # Return formatted delivery date
    return delivery_date_dt.strftime("%Y-%m-%d")

def get_cash_balance(as_of_date: Union[str, datetime]) -> float:
    """
    Calculate the current cash balance as of a specified date.

    The balance is computed by subtracting total stock purchase costs ('stock_orders')
    from total revenue ('sales') recorded in the transactions table up to the given date.

    Args:
        as_of_date (str or datetime): The cutoff date (inclusive) in ISO format or as a datetime object.

    Returns:
        float: Net cash balance as of the given date. Returns 0.0 if no transactions exist or an error occurs.
    """
    try:
        # Convert date to ISO format if it's a datetime object
        if isinstance(as_of_date, datetime):
            as_of_date = as_of_date.isoformat()

        # Query all transactions on or before the specified date
        transactions = pd.read_sql(
            "SELECT * FROM transactions WHERE transaction_date <= :as_of_date",
            db_engine,
            params={"as_of_date": as_of_date},
        )

        # Compute the difference between sales and stock purchases
        if not transactions.empty:
            total_sales = transactions.loc[transactions["transaction_type"] == "sales", "price"].sum()
            total_purchases = transactions.loc[transactions["transaction_type"] == "stock_orders", "price"].sum()
            return float(total_sales - total_purchases)

        return 0.0

    except Exception as e:
        print(f"Error getting cash balance: {e}")
        return 0.0


def generate_financial_report(as_of_date: Union[str, datetime]) -> Dict:
    """
    Generate a complete financial report for the company as of a specific date.

    This includes:
    - Cash balance
    - Inventory valuation
    - Combined asset total
    - Itemized inventory breakdown
    - Top 5 best-selling products

    Args:
        as_of_date (str or datetime): The date (inclusive) for which to generate the report.

    Returns:
        Dict: A dictionary containing the financial report fields:
            - 'as_of_date': The date of the report
            - 'cash_balance': Total cash available
            - 'inventory_value': Total value of inventory
            - 'total_assets': Combined cash and inventory value
            - 'inventory_summary': List of items with stock and valuation details
            - 'top_selling_products': List of top 5 products by revenue
    """
    # Normalize date input
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # Get current cash balance
    cash = get_cash_balance(as_of_date)

    # Get current inventory snapshot
    inventory_df = pd.read_sql("SELECT * FROM inventory", db_engine)
    inventory_value = 0.0
    inventory_summary = []

    # Compute total inventory value and summary by item
    for _, item in inventory_df.iterrows():
        stock_info = get_stock_level(item["item_name"], as_of_date)
        stock = stock_info["current_stock"].iloc[0]
        item_value = stock * item["unit_price"]
        inventory_value += item_value

        inventory_summary.append({
            "item_name": item["item_name"],
            "stock": stock,
            "unit_price": item["unit_price"],
            "value": item_value,
        })

    # Identify top-selling products by revenue
    top_sales_query = """
        SELECT item_name, SUM(units) as total_units, SUM(price) as total_revenue
        FROM transactions
        WHERE transaction_type = 'sales' AND transaction_date <= :date
        GROUP BY item_name
        ORDER BY total_revenue DESC
        LIMIT 5
    """
    top_sales = pd.read_sql(top_sales_query, db_engine, params={"date": as_of_date})
    top_selling_products = top_sales.to_dict(orient="records")

    return {
        "as_of_date": as_of_date,
        "cash_balance": cash,
        "inventory_value": inventory_value,
        "total_assets": cash + inventory_value,
        "inventory_summary": inventory_summary,
        "top_selling_products": top_selling_products,
    }


def search_quote_history(search_terms: List[str], limit: int = 5) -> List[Dict]:
    """
    Retrieve a list of historical quotes that match any of the provided search terms.

    The function searches both the original customer request (from `quote_requests`) and
    the explanation for the quote (from `quotes`) for each keyword. Results are sorted by
    most recent order date and limited by the `limit` parameter.

    Args:
        search_terms (List[str]): List of terms to match against customer requests and explanations.
        limit (int, optional): Maximum number of quote records to return. Default is 5.

    Returns:
        List[Dict]: A list of matching quotes, each represented as a dictionary with fields:
            - original_request
            - total_amount
            - quote_explanation
            - job_type
            - order_size
            - event_type
            - order_date
    """
    conditions = []
    params = {}

    # Build SQL WHERE clause using LIKE filters for each search term
    for i, term in enumerate(search_terms):
        param_name = f"term_{i}"
        conditions.append(
            f"(LOWER(qr.response) LIKE :{param_name} OR "
            f"LOWER(q.quote_explanation) LIKE :{param_name})"
        )
        params[param_name] = f"%{term.lower()}%"

    # Combine conditions; fallback to always-true if no terms provided
    where_clause = " AND ".join(conditions) if conditions else "1=1"

    # Final SQL query to join quotes with quote_requests
    query = f"""
        SELECT
            qr.response AS original_request,
            q.total_amount,
            q.quote_explanation,
            q.job_type,
            q.order_size,
            q.event_type,
            q.order_date
        FROM quotes q
        JOIN quote_requests qr ON q.request_id = qr.id
        WHERE {where_clause}
        ORDER BY q.order_date DESC
        LIMIT {limit}
    """

    # Execute parameterized query
    with db_engine.connect() as conn:
        result = conn.execute(text(query), params)
        return [dict(row._mapping) for row in result]

########################
########################
########################
# YOUR MULTI AGENT STARTS HERE
########################
########################
########################


import difflib
import re
from smolagents import OpenAIServerModel, ToolCallingAgent, tool

# Set up and load your env parameters and instantiate your model.
dotenv.load_dotenv()

model_settings = dict(
    model_id="gpt-4o-mini",
    api_base=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0,
)
model = OpenAIServerModel(**model_settings)
# The orchestrator must delegate one agent at a time so each step sees the previous result.
orchestrator_model = OpenAIServerModel(**model_settings, parallel_tool_calls=False)

# Catalog unit prices, used as the customer list price and the supplier restock cost.
catalog_prices = {item["item_name"]: item["unit_price"] for item in paper_supplies}

# Unit convention: catalog prices are per sheet or per single item; 1 ream = 500 sheets.
SHEETS_PER_REAM = 500
UNKNOWN_PACK_UNITS = {"packet", "pack", "box", "case", "carton", "bundle"}

# A product word in the request must also appear in the catalog name (e.g. cardstock is never sold as colored paper).
PRODUCT_WORDS = {
    "cardstock": ("cardstock", "cover stock"), "card stock": ("cardstock", "cover stock"),
    "cardboard": ("cardboard",), "glossy": ("glossy",), "matte": ("matte",), "recycled": ("recycled",),
    "kraft": ("kraft",), "construction": ("construction",), "poster": ("poster",), "banner": ("banner",),
    "envelope": ("envelope",), "napkin": ("napkin",), "cup": ("cup",), "plate": ("plate",),
    "streamer": ("streamer",), "tape": ("tape",), "flyer": ("flyer",), "photo": ("photo",),
    "ticket": ("ticket",), "balloon": ("balloon",),
}

# Generic wording that always means one catalog item, applied when the agent leaves catalog_item empty.
CATALOG_ALIASES = {
    "printer paper": "Standard copy paper", "printing paper": "Standard copy paper",
    "copy paper": "Standard copy paper", "copier paper": "Standard copy paper",
}

# Order lines for the request being handled, plus request-level state (quote discount, first transaction row).
# handle_request resets both; tools refer to lines by number.
order_lines: List[Dict] = []
order_state: Dict = {}


def resolve_item_name(item_name: str) -> Union[str, None]:
    """Return the exact catalog name for a case-insensitive match, or None."""
    lookup = {name.lower(): name for name in catalog_prices}
    return lookup.get(item_name.strip().lower())


def unknown_item_message(item_name: str) -> str:
    """Explain that an item is not in the catalog and suggest close catalog names."""
    close = difflib.get_close_matches(item_name.lower(), [n.lower() for n in catalog_prices], n=3, cutoff=0.4)
    names = [resolve_item_name(n) for n in close]
    hint = f" Closest catalog names: {', '.join(names)}." if names else " No similar catalog item."
    return f"'{item_name}' is not an exact catalog name.{hint}"


def units_per(unit: str) -> Union[int, None]:
    """Catalog units in one customer unit (1 for sheets or single items), or None if the pack size is unknown."""
    unit = unit.strip().lower().rstrip("s")
    if "ream" in unit:
        return SHEETS_PER_REAM
    if unit in UNKNOWN_PACK_UNITS:
        return None
    return 1


def product_mismatch(requested_item: str, catalog_item: str) -> Union[str, None]:
    """Return why a catalog item is a different product from the request, or None if it matches."""
    requested, catalog = requested_item.lower(), catalog_item.lower()
    matched_words = [word for word in PRODUCT_WORDS if word in requested]
    for word in matched_words:
        if not any(stem in catalog for stem in PRODUCT_WORDS[word]):
            options = [n for n in catalog_prices if any(stem in n.lower() for stem in PRODUCT_WORDS[word])]
            hint = f" Catalog items that are {word}: {', '.join(options)}" if options else f" No catalog item is {word}"
            return f"the request is for {word}, but {catalog_item} is a different product.{hint}"
    sizes = set(re.findall(r"\ba[345]\b", requested))
    catalog_sizes = set(re.findall(r"\ba[345]\b", catalog))
    if sizes and catalog_sizes and not sizes & catalog_sizes:
        return f"the request is for {'/'.join(s.upper() for s in sizes)} size, but {catalog_item} is a different size"
    if sizes & {"a3", "a5"} and not matched_words:
        return f"{'/'.join(s.upper() for s in sizes)} size paper is not stocked"
    return None


def same_requested_line(requested_item: str, quantity: int) -> Union[Dict, None]:
    """Find a registered line this call repeats: same wording, or a shorter retry of it at the same quantity."""
    words = set(re.findall(r"[a-z0-9%]+", requested_item.lower()))
    for l in order_lines:
        existing = set(re.findall(r"[a-z0-9%]+", l["requested_item"].lower()))
        if l["requested_item"].lower() == requested_item.strip().lower():
            return l
        if l["quantity"] == int(quantity) and words < existing:
            return l
    return None


def catalog_options(requested_item: str) -> List[str]:
    """Catalog items matching a product word in the request (e.g. all cardstock items for 'colorful cardstock')."""
    words = [w for w in PRODUCT_WORDS if w in requested_item.lower()]
    return [n for n in catalog_prices if words and all(any(stem in n.lower() for stem in PRODUCT_WORDS[w]) for w in words)]


def find_line(line: int) -> Union[Dict, None]:
    """Return the order line with this number, or None."""
    return next((l for l in order_lines if l["line"] == line), None)


def bulk_discount_rate(total_units: int) -> float:
    """Return the bulk discount rate for an order with this many units in total."""
    if total_units >= 5000:
        return 0.15
    if total_units >= 1000:
        return 0.10
    if total_units >= 500:
        return 0.05
    return 0.0


"""Set up tools for your agents to use, these should be methods that combine the database functions above
 and apply criteria to them to ensure that the flow of the system is correct."""


# Tools for inventory agent

@tool
def check_inventory(as_of_date: str) -> str:
    """
    List every catalog item with its exact name and units in stock on a date.
    Use it to map a customer's wording to an exact catalog item name.

    Args:
        as_of_date: Date in YYYY-MM-DD format.
    """
    in_stock = get_all_inventory(as_of_date)
    lines = [f"{name}: {int(in_stock.get(name, 0))}" for name in catalog_prices]
    return "Exact catalog name: units in stock\n" + "\n".join(lines)


@tool
def check_stock_level(
    requested_item: str, quantity: int, unit: str, catalog_item: str, request_date: str, needed_by: str
) -> str:
    """
    Register one requested order line and check whether stock covers it. Call once per requested line.

    Args:
        requested_item: The customer's own wording for the item, e.g. "heavy cardstock (white)".
        quantity: Quantity as the customer wrote it, e.g. 500.
        unit: Unit as the customer wrote it, e.g. "sheets", "reams", "rolls", "packets".
        catalog_item: Exact catalog name of the same product, or "" if no catalog item is that product.
        request_date: Request date, YYYY-MM-DD.
        needed_by: Customer delivery deadline, YYYY-MM-DD.
    """
    line = same_requested_line(requested_item, quantity)
    if line is None:
        line = {"line": len(order_lines) + 1, "requested_item": requested_item.strip()}
        order_lines.append(line)
    requested_item = line["requested_item"]  # retries are always judged against the customer's original wording
    # A line declined after a product mismatch keeps that reason: no exact match, no substitution.
    declined_reason = "no_match" if line.get("rejected") else "not_carried"
    line.update(quantity=int(quantity), unit=unit, request_date=request_date, needed_by=needed_by,
                catalog_item=None, units=None, status="UNAVAILABLE", reason=declined_reason)
    prefix = f"Line {line['line']} ({requested_item}):"
    if catalog_item.strip().lower() == "none":
        line["reason"] = "no_match"
        return f"{prefix} UNAVAILABLE, declined: no exact catalog match."
    if not catalog_item.strip():
        catalog_item = next((item for alias, item in CATALOG_ALIASES.items() if alias in requested_item.lower()), "")
    if not catalog_item:
        options = catalog_options(requested_item)
        if options and not line.get("rejected"):
            return (f"{prefix} NOT REGISTERED, the catalog has matching items: {', '.join(options)}. Call again with "
                    f"one of them if it is the same product, or with catalog_item 'none' to decline.")
        return f"{prefix} UNAVAILABLE, no matching catalog item."
    exact_name = resolve_item_name(catalog_item)
    if exact_name is None:
        return f"{prefix} {unknown_item_message(catalog_item)} Call again with an exact name or ''."
    mismatch = product_mismatch(requested_item, exact_name)
    if mismatch:
        line.update(reason="no_match", rejected=True)
        return f"{prefix} REJECTED, {mismatch}. Call again with a matching catalog item, or '' if none."
    factor = units_per(unit)
    if factor is None:
        line["reason"] = "unit"
        return f"{prefix} UNAVAILABLE, the number of items per {unit} is unknown; the customer must confirm it."
    units = int(quantity) * factor
    line.update(catalog_item=exact_name, units=units)
    stock = int(get_stock_level(exact_name, request_date)["current_stock"].iloc[0])
    conversion = f" ({quantity} {unit} x {factor} = {units} sheets)" if factor > 1 else ""
    if stock >= units:
        line.update(status="AVAILABLE", reason=None)
        return f"{prefix} AVAILABLE, {units} x {exact_name}{conversion}."
    line["status"] = "SHORT"
    return f"{prefix} SHORT, {units} x {exact_name} wanted{conversion}, {stock} in stock. Call reorder_stock({line['line']})."


@tool
def reorder_stock(line: int) -> str:
    """
    Restock a SHORT order line from the supplier: buys the shortfall plus the item's reorder level.
    Refuses if the supplier cannot deliver by the customer's deadline or cash is short.

    Args:
        line: Order line number returned by check_stock_level.
    """
    order_line = find_line(line)
    if order_line is None or order_line["status"] != "SHORT":
        return f"Line {line} is not a SHORT line; nothing to reorder."
    item, date = order_line["catalog_item"], order_line["request_date"]
    stock = int(get_stock_level(item, date)["current_stock"].iloc[0])
    min_level = pd.read_sql(
        "SELECT min_stock_level FROM inventory WHERE item_name = :name", db_engine, params={"name": item}
    )
    buffer = int(min_level["min_stock_level"].iloc[0]) if not min_level.empty else 100
    quantity = order_line["units"] - stock + buffer
    delivery_date = get_supplier_delivery_date(date, quantity)
    if delivery_date > order_line["needed_by"]:
        order_line.update(status="UNAVAILABLE", reason="late")
        return f"Line {line}: UNAVAILABLE, supplier delivery {delivery_date} is after the {order_line['needed_by']} deadline."
    cost = round(quantity * catalog_prices[item], 2)
    if cost > get_cash_balance(date):
        order_line.update(status="UNAVAILABLE", reason="restock")
        return f"Line {line}: UNAVAILABLE, restock not possible right now."
    create_transaction(item, "stock_orders", quantity, cost, date)
    order_line.update(status="AVAILABLE", reason=None)
    return f"Line {line}: AVAILABLE, restock arriving {delivery_date}, before the {order_line['needed_by']} deadline."


# Tools for quoting agent

@tool
def search_past_quotes(search_terms: list) -> str:
    """
    Find similar past quotes to guide pricing and wording.

    Args:
        search_terms: One or two short keywords, e.g. ["cardstock"] or ["ceremony"].
    """
    quotes = search_quote_history(search_terms, limit=3)
    if not quotes:
        return "No similar past quotes."
    return "\n".join(
        f"- ${q['total_amount']} ({q['order_size']} {q['event_type']}): {q['quote_explanation'][:200]}"
        for q in quotes
    )


@tool
def calculate_quote() -> str:
    """
    Price every AVAILABLE order line at list price with one bulk discount based on the total units.
    """
    available = [l for l in order_lines if l["status"] == "AVAILABLE"]
    if not available:
        return "No available lines to price."
    total_units = sum(l["units"] for l in available)
    rate = bulk_discount_rate(total_units)
    order_state.update(total_units=total_units, rate=rate)
    output = []
    for l in available:
        l["line_total"] = round(l["units"] * catalog_prices[l["catalog_item"]] * (1 - rate), 2)
        l["status"] = "QUOTED"
        output.append(f"Line {l['line']}: {l['units']} x {l['catalog_item']} less {rate:.0%} = ${l['line_total']:.2f}")
    output.append(f"Bulk discount {rate:.0%} for {total_units} units. Total ${sum(l['line_total'] for l in available):.2f}")
    return "\n".join(output)


# Tools for ordering agent

@tool
def fulfill_order() -> str:
    """
    Record the sale of every QUOTED order line at its quoted price, checking stock line by line.
    """
    quoted = [l for l in order_lines if l["status"] == "QUOTED"]
    if not quoted:
        return "No quoted lines to sell."
    results = []
    for order_line in quoted:
        item, units, date = order_line["catalog_item"], order_line["units"], order_line["request_date"]
        stock = int(get_stock_level(item, date)["current_stock"].iloc[0])
        if stock < units:
            order_line.update(status="FAILED", reason="sale_failed")
            results.append(f"Line {order_line['line']}: NOT FULFILLED, only {stock} x {item} in stock.")
            continue
        create_transaction(item, "sales", units, order_line["line_total"], date)
        order_line.update(status="SOLD", reason=None)
        results.append(f"Line {order_line['line']}: SOLD {units} x {item} for ${order_line['line_total']:.2f}.")
    return "\n".join(results)


@tool
def financial_summary(as_of_date: str) -> str:
    """
    Get the company's cash, inventory value and top sellers on a date. Internal use only.

    Args:
        as_of_date: Date in YYYY-MM-DD format.
    """
    report = generate_financial_report(as_of_date)
    top = ", ".join(p["item_name"] for p in report["top_selling_products"] if p["item_name"])
    return (
        f"Cash: ${report['cash_balance']:.2f}, inventory value: ${report['inventory_value']:.2f}, "
        f"top sellers: {top or 'none'}"
    )


# Customer reply, built from the order lines and the recorded sale transactions

def last_transaction_row() -> int:
    """Return the highest transaction row number, used to find the rows a request creates."""
    return int(pd.read_sql("SELECT COALESCE(MAX(rowid), 0) AS last_row FROM transactions", db_engine)["last_row"].iloc[0])


def match_recorded_sales() -> Dict[int, Dict]:
    """Match SOLD lines to the sale rows recorded during this request (same item, units and price)."""
    rows = pd.read_sql(
        "SELECT item_name, units, price FROM transactions WHERE transaction_type = 'sales' AND rowid > :start",
        db_engine,
        params={"start": order_state["start_row"]},
    ).to_dict(orient="records")
    matched = {}
    for l in order_lines:
        if l["status"] != "SOLD":
            continue
        for row in rows:
            if row["item_name"] == l["catalog_item"] and int(row["units"]) == l["units"] and abs(row["price"] - l["line_total"]) < 0.005:
                matched[l["line"]] = row
                rows.remove(row)
                break
    return matched


def decline_reason(order_line: Dict) -> str:
    """Customer-facing reason for a line that was not sold."""
    reasons = {
        "not_carried": "we don't carry this product.",
        "no_match": "we don't carry this exact product, and we won't substitute a different one without your approval.",
        "unit": f"please tell us how many items are in each {order_line['unit'].rstrip('s')} so we can quote it.",
        "late": f"our supplier cannot deliver it before your {order_line['needed_by']} deadline.",
        "restock": "we cannot restock it in time.",
    }
    return reasons.get(order_line["reason"], "we could not complete this line, so it has not been charged.")


def compose_customer_reply() -> str:
    """Confirm only lines with a recorded sale; give a specific reason for every other line."""
    sales = match_recorded_sales()
    confirmed = [l for l in order_lines if l["line"] in sales]
    declined = [l for l in order_lines if l not in confirmed]
    parts = ["Thank you for your request."]
    if confirmed:
        rate = order_state.get("rate", 0.0)
        parts.append(f"\nConfirmed for delivery by {confirmed[0]['needed_by']}:")
        for l in confirmed:
            sale = sales[l["line"]]
            units, item = int(sale["units"]), sale["item_name"]
            conversion = f" = {units:,} sheets at {SHEETS_PER_REAM} sheets per ream" if units != l["quantity"] else ""
            discount = f" less {rate:.0%}" if rate else ""
            parts.append(
                f"- {l['quantity']:,} {l['unit']} of {l['requested_item']}{conversion}: supplied as {item}, "
                f"{units:,} x ${catalog_prices[item]:.2f}{discount} = ${sale['price']:,.2f}"
            )
        total = sum(sales[l["line"]]["price"] for l in confirmed)
        if rate:
            parts.append(
                f"Bulk discount: {rate:.0%}, because the quoted order totals {order_state['total_units']:,} units "
                f"(5% from 500 units, 10% from 1,000, 15% from 5,000)."
            )
        else:
            parts.append("No bulk discount: orders under 500 units are charged at list price.")
        parts.append(f"Total: ${total:,.2f}")
    else:
        parts.append("\nUnfortunately we cannot confirm any items from this request.")
    if declined:
        parts.append("\nNot supplied:")
        for l in declined:
            parts.append(f"- {l['quantity']:,} {l['unit']} of {l['requested_item']}: {decline_reason(l)}")
    return "\n".join(parts)


# Set up your agents and create an orchestration agent that will manage them.

inventory_agent = ToolCallingAgent(
    tools=[check_inventory, check_stock_level, reorder_stock],
    model=model,
    name="inventory_agent",
    description=(
        "Registers each requested line with the customer's wording, quantity and unit, maps it to a catalog "
        "item, checks stock and restocks when short. Give it the full request, request date and deadline."
    ),
    instructions=(
        "1. Call check_inventory ONCE with the request date. Every name in that list is a catalog item we sell "
        "and can restock, even when its stock is 0.\n"
        "2. For EVERY requested line, call check_stock_level once with the customer's own wording as "
        "requested_item, the quantity and unit exactly as written (e.g. 500 and 'reams'; use 'units' if the "
        "customer gives no unit), the exact catalog name of the same product, the request date and the deadline. "
        "Quantities in reams are fine: the tool converts them to sheets. Match by product type; size, colour "
        "and quality words may be ignored (e.g. 'A4 glossy paper' -> 'Glossy paper', 'printer paper', "
        "'printing paper' or 'copy paper' -> 'Standard copy paper', 'poster board' -> "
        "'Large poster paper (24x36 inches)'), but never switch "
        "product type (cardstock is not colored paper). Use catalog_item '' only when no catalog item is that "
        "kind of product (e.g. balloons, tickets), never because stock is low. To retry a line, reuse its original "
        "requested_item wording. If the tool says REJECTED, call it again with a matching item or ''.\n"
        "3. If a line is SHORT, call reorder_stock with its line number.\n"
        "4. Final answer: the latest status of each line."
    ),
    max_steps=12,
)

quoting_agent = ToolCallingAgent(
    tools=[search_past_quotes, calculate_quote],
    model=model,
    name="quoting_agent",
    description="Prices all available order lines with the bulk discount.",
    instructions=(
        "Call search_past_quotes once with one product keyword, then call calculate_quote once. "
        "Final answer: the calculate_quote output."
    ),
    max_steps=4,
)

sales_agent = ToolCallingAgent(
    tools=[fulfill_order, financial_summary],
    model=model,
    name="sales_agent",
    description="Finalizes all quoted order lines. Give it the request date.",
    instructions=(
        "Call fulfill_order once, then call financial_summary once with the request date as a health check. "
        "Final answer: the SOLD or NOT FULFILLED result for each line."
    ),
    max_steps=10,
)

# Replace smolagents' default verbose report format so workers return compact results.
for worker in (inventory_agent, quoting_agent, sales_agent):
    worker.prompt_templates["managed_agent"]["task"] = (
        "You are '{{name}}'. Task from your manager:\n{{task}}\n"
        "Follow your instructions and put the complete result in final_answer."
    )

def all_lines_finalized(final_answer, memory, agent=None) -> bool:
    """Orchestrator final-answer check: every line must be declined, sold or failed before it finishes."""
    for status, next_step in (("SHORT", "ask inventory_agent to reorder them"),
                              ("AVAILABLE", "ask quoting_agent to price them"),
                              ("QUOTED", "ask sales_agent to finalize them")):
        pending = [str(l["line"]) for l in order_lines if l["status"] == status]
        if pending:
            raise ValueError(f"Lines {', '.join(pending)} are still {status}: {next_step} before finishing.")
    return True


orchestrator = ToolCallingAgent(
    tools=[],
    model=orchestrator_model,
    managed_agents=[inventory_agent, quoting_agent, sales_agent],
    name="orchestrator",
    instructions=(
        "You coordinate customer paper-supply requests for Northfield Paper Works. The request date is the "
        "'Date of request' at the end of the message; the deadline is the date the customer needs delivery by. Steps:\n"
        "1. Send inventory_agent every requested line exactly as the customer wrote it (quantity, unit and "
        "description), plus the request date and deadline.\n"
        "2. If any line is AVAILABLE, ask quoting_agent to price the available lines.\n"
        "3. If lines were quoted, ask sales_agent to finalize the quoted lines for the request date.\n"
        "Call one agent at a time and wait for its answer. Call each agent once, unless a check tells you lines "
        "are still pending.\n"
        "4. Final answer: one short internal summary of the outcome. The customer reply is generated from "
        "the recorded sales."
    ),
    final_answer_checks=[all_lines_finalized],
    max_steps=9,
)


def handle_request(request_text: str) -> str:
    """Run one request through the agents and return a customer reply built from the recorded outcome."""
    order_lines.clear()
    order_state.clear()
    order_state["start_row"] = last_transaction_row()
    try:
        orchestrator.run(request_text)
    except Exception as e:
        print(f"Error handling request: {e}")
    if not order_lines:
        return "Sorry, we could not process your request right now. Please contact us to complete your order."
    return compose_customer_reply()



# Run your test scenarios by writing them here. Make sure to keep track of them.

def run_test_scenarios():
    
    print("Initializing Database...")
    init_database(db_engine)
    try:
        quote_requests_sample = pd.read_csv("quote_requests_sample.csv")
        quote_requests_sample["request_date"] = pd.to_datetime(
            quote_requests_sample["request_date"], format="%m/%d/%y", errors="coerce"
        )
        quote_requests_sample.dropna(subset=["request_date"], inplace=True)
        quote_requests_sample = quote_requests_sample.sort_values("request_date")
    except Exception as e:
        print(f"FATAL: Error loading test data: {e}")
        return

    # Get initial state
    initial_date = quote_requests_sample["request_date"].min().strftime("%Y-%m-%d")
    report = generate_financial_report(initial_date)
    current_cash = report["cash_balance"]
    current_inventory = report["inventory_value"]

    ############
    ############
    ############
    # INITIALIZE YOUR MULTI AGENT SYSTEM HERE
    ############
    ############
    ############

    results = []
    for idx, row in quote_requests_sample.iterrows():
        request_date = row["request_date"].strftime("%Y-%m-%d")

        print(f"\n=== Request {idx+1} ===")
        print(f"Context: {row['job']} organizing {row['event']}")
        print(f"Request Date: {request_date}")
        print(f"Cash Balance: ${current_cash:.2f}")
        print(f"Inventory Value: ${current_inventory:.2f}")

        # Process request
        request_with_date = f"{row['request']} (Date of request: {request_date})"

        ############
        ############
        ############
        # USE YOUR MULTI AGENT SYSTEM TO HANDLE THE REQUEST
        ############
        ############
        ############

        response = handle_request(request_with_date)

        # Update state
        report = generate_financial_report(request_date)
        current_cash = report["cash_balance"]
        current_inventory = report["inventory_value"]

        print(f"Response: {response}")
        print(f"Updated Cash: ${current_cash:.2f}")
        print(f"Updated Inventory: ${current_inventory:.2f}")

        results.append(
            {
                "request_id": idx + 1,
                "request_date": request_date,
                "cash_balance": current_cash,
                "inventory_value": current_inventory,
                "response": response,
            }
        )

        time.sleep(1)

    # Final report
    final_date = quote_requests_sample["request_date"].max().strftime("%Y-%m-%d")
    final_report = generate_financial_report(final_date)
    print("\n===== FINAL FINANCIAL REPORT =====")
    print(f"Final Cash: ${final_report['cash_balance']:.2f}")
    print(f"Final Inventory: ${final_report['inventory_value']:.2f}")

    # Save results
    pd.DataFrame(results).to_csv("test_results.csv", index=False)
    return results


if __name__ == "__main__":
    results = run_test_scenarios()

