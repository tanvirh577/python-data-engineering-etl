import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

# .env ফাইল থেকে গোপন তথ্য লোড করা
load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# ১. Extract: স্যাম্পল সেলস ডাটা
data = [
    {"order_id": 201, "product": "MacBook Pro", "category": "Electronics", "price": 180000, "quantity": 1},
    {"order_id": 202, "product": "Mechanical Keyboard", "category": "Accessories", "price": 4500, "quantity": 2},
    {"order_id": 203, "product": "4K Monitor", "category": "Electronics", "price": 35000, "quantity": 1}
]

df = pd.DataFrame(data)
df["total_amount"] = df["price"] * df["quantity"]

# ২. PostgreSQL কানেকশন
connection_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(connection_url)

# ৩. Load & Verify
try:
    df.to_sql("sales_pg", con=engine, if_exists="replace", index=False)
    print("সফল! সিকিউর কানেকশনের মাধ্যমে PostgreSQL-এ ডাটা সেভ হয়েছে।")

    result_df = pd.read_sql("SELECT * FROM sales_pg", con=engine)
    print(result_df)
except Exception as e:
    print("কানেকশন এরর:", e)
