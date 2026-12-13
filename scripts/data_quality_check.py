
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

files = [
    "customers.csv",
    "products.csv",
    "subscriptions.csv",
    "transactions.csv",
    "usage_logs.csv",
    "support_tickets.csv"
]

print("=" * 60)
print("INSIGHTAI - DATA QUALITY REPORT")
print("=" * 60)

for file in files:

    file_path = RAW_DIR / file
    df = pd.read_csv(file_path)

    print("\nDataset:", file)
    print("-" * 50)

    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:", df.duplicated().sum())

    print("\nColumn Data Types:")
    print(df.dtypes)

print("\nData quality check completed.")
