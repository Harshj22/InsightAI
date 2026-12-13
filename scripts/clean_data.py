
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 55)
print("INSIGHTAI - DATA CLEANING")
print("=" * 55)


# 1. Customers
customers = pd.read_csv(RAW_DIR / "customers.csv")

# Repair intentionally corrupted IDs in this synthetic dataset
customers["customer_id"] = (
    customers["customer_name"].str.extract(r"(\d+)$")[0].astype(int)
)

customers["city"] = customers["city"].fillna("Unknown")
customers["currency"] = customers["currency"].fillna("Unknown")

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"], errors="coerce"
)

customers = customers.drop_duplicates(subset="customer_id")

customers.to_csv(PROCESSED_DIR / "customers_clean.csv", index=False)

print("Customers cleaned:", len(customers))


# 2. Products
products = pd.read_csv(RAW_DIR / "products.csv")

products = products.drop_duplicates(subset="product_id")

products.to_csv(PROCESSED_DIR / "products_clean.csv", index=False)

print("Products cleaned:", len(products))


# 3. Subscriptions
subscriptions = pd.read_csv(RAW_DIR / "subscriptions.csv")

subscriptions["start_date"] = pd.to_datetime(
    subscriptions["start_date"], errors="coerce"
)

subscriptions = subscriptions.drop_duplicates(
    subset="subscription_id"
)

subscriptions.to_csv(
    PROCESSED_DIR / "subscriptions_clean.csv", index=False
)

print("Subscriptions cleaned:", len(subscriptions))


# 4. Transactions
transactions = pd.read_csv(RAW_DIR / "transactions.csv")

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"], errors="coerce"
)

transactions = transactions.drop_duplicates(
    subset="transaction_id"
)

transactions.to_csv(
    PROCESSED_DIR / "transactions_clean.csv", index=False
)

print("Transactions cleaned:", len(transactions))


# 5. Usage Logs
usage_logs = pd.read_csv(RAW_DIR / "usage_logs.csv")

usage_logs["usage_date"] = pd.to_datetime(
    usage_logs["usage_date"], errors="coerce"
)

usage_logs = usage_logs.drop_duplicates(subset="usage_id")

usage_logs.to_csv(
    PROCESSED_DIR / "usage_logs_clean.csv", index=False
)

print("Usage logs cleaned:", len(usage_logs))


# 6. Support Tickets
support_tickets = pd.read_csv(RAW_DIR / "support_tickets.csv")

support_tickets["ticket_date"] = pd.to_datetime(
    support_tickets["ticket_date"], errors="coerce"
)

support_tickets = support_tickets.drop_duplicates(
    subset="ticket_id"
)

# Keep missing resolution hours and satisfaction scores as null

support_tickets.to_csv(
    PROCESSED_DIR / "support_tickets_clean.csv", index=False
)

print("Support tickets cleaned:", len(support_tickets))


print("\n" + "=" * 55)
print("DATA CLEANING COMPLETED")
print("=" * 55)

print("Cleaned files saved in:", PROCESSED_DIR)
