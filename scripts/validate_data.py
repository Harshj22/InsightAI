
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"

print("=" * 60)
print("INSIGHTAI - DATA VALIDATION REPORT")
print("=" * 60)

datasets = {
    "customers": "customers_clean.csv",
    "products": "products_clean.csv",
    "subscriptions": "subscriptions_clean.csv",
    "transactions": "transactions_clean.csv",
    "usage_logs": "usage_logs_clean.csv",
    "support_tickets": "support_tickets_clean.csv"
}

primary_keys = {
    "customers": "customer_id",
    "products": "product_id",
    "subscriptions": "subscription_id",
    "transactions": "transaction_id",
    "usage_logs": "usage_id",
    "support_tickets": "ticket_id"
}

date_columns = {
    "customers": ["signup_date"],
    "subscriptions": ["start_date"],
    "transactions": ["transaction_date"],
    "usage_logs": ["usage_date"],
    "support_tickets": ["ticket_date"]
}

data = {}

for name, filename in datasets.items():

    df = pd.read_csv(DATA_DIR / filename)
    data[name] = df

    key = primary_keys[name]

    print(f"\nDataset: {name}")
    print("-" * 45)

    print("Total Rows:", len(df))
    print("Duplicate Primary Keys:", df[key].duplicated().sum())
    print("Missing Values:", df.isnull().sum().sum())

    if name in date_columns:
        for col in date_columns[name]:
            dates = pd.to_datetime(df[col], errors="coerce")
            print(f"{col} invalid dates:", dates.isna().sum())

    print("Validation Status:",
          "PASS" if not df[key].duplicated().any() else "FAIL")


# Foreign key validation
print("\n" + "=" * 60)
print("FOREIGN KEY VALIDATION")
print("=" * 60)

checks = {
    "subscriptions.customer_id": (
        "subscriptions", "customer_id", "customers", "customer_id"
    ),
    "subscriptions.product_id": (
        "subscriptions", "product_id", "products", "product_id"
    ),
    "transactions.customer_id": (
        "transactions", "customer_id", "customers", "customer_id"
    ),
    "transactions.subscription_id": (
        "transactions", "subscription_id", "subscriptions", "subscription_id"
    ),
    "usage_logs.customer_id": (
        "usage_logs", "customer_id", "customers", "customer_id"
    ),
    "support_tickets.customer_id": (
        "support_tickets", "customer_id", "customers", "customer_id"
    )
}

for label, check in checks.items():

    child_table, child_col, parent_table, parent_col = check

    invalid = ~data[child_table][child_col].isin(
        data[parent_table][parent_col]
    )

    print(label, "invalid references:", invalid.sum())


print("\n" + "=" * 60)
print("VALIDATION CHECK COMPLETED")
print("=" * 60)
