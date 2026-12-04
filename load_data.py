import os
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.types import NVARCHAR

DATA_DIR = Path("data")

# Connection settings. I'm using SQL Server LocalDB so that's the default server.
# If you use SQL Server Express it is usually localhost\SQLEXPRESS instead.
# The r in front of the string stops Python from reading the backslash as a special character.
SERVER = os.getenv("OLIST_SERVER", r"(localdb)\MSSQLLocalDB")
DATABASE = os.getenv("OLIST_DATABASE", "OlistAnalytics")
DRIVER = os.getenv("OLIST_DRIVER", "ODBC Driver 17 for SQL Server")
USER = os.getenv("OLIST_USER")
PASSWORD = os.getenv("OLIST_PASSWORD")

# The geolocation file has about 1 million rows and none of my queries use it,
# so I skip it to save time. Change to True if you want it loaded anyway.
LOAD_GEOLOCATION = False

# Each CSV file maps to a table name and a list of columns that contain dates.
# I list the date columns so pandas reads them as real dates and not as plain text.
FILES = {
    "olist_customers_dataset.csv": ("customers", []),
    "olist_orders_dataset.csv": (
        "orders",
        [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    ),
    "olist_order_items_dataset.csv": ("order_items", ["shipping_limit_date"]),
    "olist_order_payments_dataset.csv": ("order_payments", []),
    "olist_order_reviews_dataset.csv": (
        "order_reviews",
        ["review_creation_date", "review_answer_timestamp"],
    ),
    "olist_products_dataset.csv": ("products", []),
    "olist_sellers_dataset.csv": ("sellers", []),
    "olist_geolocation_dataset.csv": ("geolocation", []),
    "product_category_name_translation.csv": ("category_translation", []),
}


def make_engine():
    # Builds the connection to SQL Server.
    parts = [f"DRIVER={{{DRIVER}}}", f"SERVER={SERVER}", f"DATABASE={DATABASE}"]
    if USER and PASSWORD:
        # log in with a username and password if they were given
        parts += [f"UID={USER}", f"PWD={PASSWORD}"]
    else:
        # otherwise log in with my Windows account
        parts.append("Trusted_Connection=yes")
    # this stops certificate errors when connecting to a local server
    parts.append("TrustServerCertificate=yes")
    odbc = ";".join(parts) + ";"
    url = "mssql+pyodbc:///?odbc_connect=" + quote_plus(odbc)
    # fast_executemany makes the inserts a lot faster
    return create_engine(url, fast_executemany=True)


def text_types(df):
    # By default pandas makes text columns very big in SQL Server.
    # This sets text columns to NVARCHAR(200), or NVARCHAR(MAX) if the text is longer
    # (like the review comments). I used NVARCHAR and not VARCHAR so the
    # Portuguese accents (like ã and ç) are saved correctly.
    types = {}
    for col in df.columns:
        # skip columns that aren't text (numbers and dates)
        if not (pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col])):
            continue
        longest = df[col].dropna().astype(str).str.len().max()
        # if the whole column is empty there is no max, so use 0
        longest = 0 if pd.isna(longest) else int(longest)
        types[col] = NVARCHAR(200) if longest <= 200 else NVARCHAR(None)
    return types


def main():
    engine = make_engine()
    # go through each CSV one by one
    for filename, (table, date_cols) in FILES.items():
        if table == "geolocation" and not LOAD_GEOLOCATION:
            print("Skipping geolocation (LOAD_GEOLOCATION is False)")
            continue
        path = DATA_DIR / filename
        # if a file is missing, print a message and move on instead of crashing
        if not path.exists():
            print(f"Skipping {filename} (not found in {DATA_DIR}/)")
            continue
        df = pd.read_csv(path, parse_dates=date_cols)
        # if_exists="replace" means running the script again just rebuilds the table
        # chunksize sends the rows in batches of 10,000 so it doesn't use too much memory
        df.to_sql(
            table,
            engine,
            if_exists="replace",
            index=False,
            dtype=text_types(df),
            chunksize=10000,
        )
        print(f"Loaded {table}: {len(df):,} rows")
    print(f"Done. Data is in the {DATABASE} database on {SERVER}")


if __name__ == "__main__":
    main()