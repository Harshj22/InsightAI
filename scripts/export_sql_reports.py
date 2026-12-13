
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
import os
import re

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
SQL_DIR = BASE_DIR / "sql"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

db_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(db_url)

output_file = OUTPUT_DIR / "InsightAI_SQL_Analytics.xlsx"

try:
    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

        for sql_file in sorted(SQL_DIR.glob("*.sql")):

            content = sql_file.read_text(encoding="utf-8")
            queries = content.split(";")

            for number, query in enumerate(queries, start=1):

                query = query.strip()

                if not query or not re.match(
                    r"^(SELECT|WITH)\b", query, re.IGNORECASE
                ):
                    continue

                df = pd.read_sql_query(query, engine)

                sheet_name = f"{sql_file.stem[:20]}_{number}"[:31]

                df.to_excel(
                    writer,
                    sheet_name=sheet_name,
                    index=False
                )

                print(f"Exported: {sheet_name}")

    print("\nExcel report generated successfully!")
    print(output_file)

except Exception as e:
    print("Error:", e)

finally:
    engine.dispose()
