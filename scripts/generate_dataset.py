
import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

print("Generating InsightAI SaaS dataset...")


# 1. Products
products = pd.DataFrame({
    "product_id": range(1, 501),
    "product_name": [f"Product_{i}" for i in range(1, 501)],
    "category": np.random.choice(
        ["Analytics", "CRM", "Marketing", "Automation"],
        500
    ),
    "monthly_price": np.random.choice(
        [9, 19, 29, 49, 99, 149, 199],
        500
    )
})


# 2. Customers
n_customers = 50000

customers = pd.DataFrame({
    "customer_id": range(1, n_customers + 1),
    "customer_name": [f"Customer_{i}" for i in range(1, n_customers + 1)],
    "age": np.random.randint(18, 65, n_customers),
    "gender": np.random.choice(
        ["Male", "Female", "Other"],
        n_customers
    ),
    "city": np.random.choice(
        ["Mumbai", "Delhi", "Ahmedabad", "Pune", "Bangalore",
         "Hyderabad", "Chennai", None],
        n_customers
    ),
    "signup_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2022-01-01", "2026-11-30"),
            n_customers
        )
    ),
    "currency": np.random.choice(
        ["INR", "USD", "EUR", None],
        n_customers
    )
})


# 3. Subscriptions
n_subscriptions = 65000

subscriptions = pd.DataFrame({
    "subscription_id": range(1, n_subscriptions + 1),
    "customer_id": np.random.randint(1, n_customers + 1, n_subscriptions),
    "product_id": np.random.randint(1, 501, n_subscriptions),
    "plan": np.random.choice(
        ["Basic", "Standard", "Premium", "Enterprise"],
        n_subscriptions
    ),
    "start_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2022-01-01", "2026-11-30"),
            n_subscriptions
        )
    ),
    "status": np.random.choice(
        ["Active", "Cancelled", "Trial", "Past Due"],
        n_subscriptions,
        p=[0.60, 0.20, 0.12, 0.08]
    )
})


# 4. Transactions
n_transactions = 120000

transactions = pd.DataFrame({
    "transaction_id": range(1, n_transactions + 1),
    "customer_id": np.random.randint(1, n_customers + 1, n_transactions),
    "subscription_id": np.random.randint(1, n_subscriptions + 1, n_transactions),
    "transaction_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2022-01-01", "2026-11-30"),
            n_transactions
        )
    ),
    "amount": np.random.choice(
        [9, 19, 29, 49, 99, 149, 199, 299, 499],
        n_transactions
    ),
    "payment_status": np.random.choice(
        ["Success", "Failed", "Refunded"],
        n_transactions,
        p=[0.85, 0.10, 0.05]
    ),
    "payment_method": np.random.choice(
        ["UPI", "Credit Card", "Debit Card", "Net Banking"],
        n_transactions
    )
})


# 5. Usage Logs
n_usage = 50000

usage_logs = pd.DataFrame({
    "usage_id": range(1, n_usage + 1),
    "customer_id": np.random.randint(1, n_customers + 1, n_usage),
    "usage_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2022-01-01", "2026-11-30"),
            n_usage
        )
    ),
    "feature_used": np.random.choice(
        ["Dashboard", "Reports", "Export", "Automation", "API"],
        n_usage
    ),
    "session_minutes": np.random.randint(1, 240, n_usage)
})


# 6. Support Tickets
n_tickets = 15000

support_tickets = pd.DataFrame({
    "ticket_id": range(1, n_tickets + 1),
    "customer_id": np.random.randint(1, n_customers + 1, n_tickets),
    "ticket_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2022-01-01", "2026-11-30"),
            n_tickets
        )
    ),
    "issue_type": np.random.choice(
        ["Technical", "Billing", "Account", "Feature Request"],
        n_tickets
    ),
    "priority": np.random.choice(
        ["Low", "Medium", "High", "Critical"],
        n_tickets
    ),
    "status": np.random.choice(
        ["Open", "In Progress", "Resolved"],
        n_tickets,
        p=[0.15, 0.20, 0.65]
    ),
    "resolution_hours": np.random.randint(1, 120, n_tickets),
    "satisfaction_score": np.random.choice(
        [1, 2, 3, 4, 5, None],
        n_tickets
    )
})


# 7. Introduce data quality issues
customers.loc[customers.index[:25], "customer_id"] = 1

support_tickets.loc[
    support_tickets["status"] != "Resolved",
    "resolution_hours"
] = np.nan


# 8. Save CSV files
datasets = {
    "customers": customers,
    "products": products,
    "subscriptions": subscriptions,
    "transactions": transactions,
    "usage_logs": usage_logs,
    "support_tickets": support_tickets
}

for name, df in datasets.items():
    file_path = RAW_DIR / f"{name}.csv"
    df.to_csv(file_path, index=False)
    print(f"{name}: {len(df):,} rows saved")


total_rows = sum(len(df) for df in datasets.values())

print("\nDataset generation completed!")
print(f"Total records: {total_rows:,}")
print(f"Files saved in: {RAW_DIR}")
