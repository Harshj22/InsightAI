
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text
import os

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data" / "processed"

db_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("TIDB_USER"),
    password=os.getenv("TIDB_PASSWORD"),
    host=os.getenv("TIDB_HOST"),
    port=int(os.getenv("TIDB_PORT", "4000")),
    database=os.getenv("TIDB_NAME"),
    query={
        "ssl_verify_cert": "true",
        "ssl_verify_identity": "true"
    }
)

engine = create_engine(
    db_url,
    pool_recycle=300,
    pool_pre_ping=True
)

files = {
    "customers": "customers_clean.csv",
    "products": "products_clean.csv",
    "subscriptions": "subscriptions_clean.csv",
    "transactions": "transactions_clean.csv",
    "usage_logs": "usage_logs_clean.csv",
    "support_tickets": "support_tickets_clean.csv"
}

date_columns = {
    "customers": ["signup_date"],
    "subscriptions": ["start_date"],
    "transactions": ["transaction_date"],
    "usage_logs": ["usage_date"],
    "support_tickets": ["ticket_date"]
}

try:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    print("MySQL connection successful!")

    with engine.connect() as connection:
        counts = {}

        for table in files:
            counts[table] = connection.execute(
                text(f"SELECT COUNT(*) FROM `{table}`")
            ).scalar()

    if any(counts.values()):
        print("Import stopped: Some tables already contain records.")
        print(counts)
        raise SystemExit

    for table, filename in files.items():

        file_path = DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        df = pd.read_csv(file_path)

        for column in date_columns.get(table, []):
            df[column] = pd.to_datetime(
                df[column], errors="coerce"
            ).dt.date

        df.to_sql(
            name=table,
            con=engine,
            if_exists="append",
            index=False,
            chunksize=1000
        )

        print(f"{table}: {len(df)} records imported")

    print("\nAll CSV files imported successfully!")

except Exception as e:
    print("\nError:", e)

finally:
    engine.dispose()
