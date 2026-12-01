import logging
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect

# .env থেকে গোপন ক্রেডেনশিয়াল লোড করা
load_dotenv()

# লগিং কনফিগারেশন (টার্মিনাল এবং 'pipeline.log' ফাইলে রেকর্ড হবে)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("pipeline.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def get_postgres_engine():
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASS")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    db = os.getenv("DB_NAME")
    
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url)

def run_pg_production_etl(input_file, table_name):
    logging.info("==========================================")
    logging.info("PostgreSQL প্রোডাকশন ETL পাইপলাইন চালু হচ্ছে...")

    try:
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"ইনপুট ফাইলটি পাওয়া যায়নি: '{input_file}'")

        # ১. Extract
        df = pd.read_csv(input_file)
        logging.info(f"Extract সফল: '{input_file}' থেকে {len(df)} টি রো পড়া হয়েছে।")

        # ২. Transform (ডাটা ক্লিনিং ও স্ট্যান্ডার্ডাইজেশন)
        df = df.drop_duplicates(subset=["order_id"], keep="first").copy()
        df["customer_name"] = df["customer_name"].fillna("Unknown Customer").str.strip().str.title()
        df["city"] = df["city"].fillna("Unknown").str.strip().str.title()
        df["product"] = df["product"].str.strip().str.upper()
        df["price"] = df["price"].astype(str).str.replace(",", "").astype(float)
        df["quantity"] = df["quantity"].fillna(1).abs().astype(int)
        df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
        df = df.dropna(subset=["order_date"])
        df["total_amount"] = df["price"] * df["quantity"]

        # ৩. Incremental Check (PostgreSQL-এ বিদ্যমান ID চেক করা)
        engine = get_postgres_engine()
        inspector = inspect(engine)

        if inspector.has_table(table_name):
            existing_df = pd.read_sql(f"SELECT order_id FROM {table_name}", con=engine)
            existing_ids = set(existing_df["order_id"])
            new_df = df[~df["order_id"].isin(existing_ids)].copy()
        else:
            new_df = df.copy()

        # ৪. Load (শুধুমাত্র নতুন ডাটা PostgreSQL-এ Append করা)
        if not new_df.empty:
            new_df.to_sql(table_name, con=engine, if_exists="append", index=False)
            logging.info(f"Load সফল: {len(new_df)} টি নতুন রেকর্ড PostgreSQL-এর '{table_name}' টেবিলে যুক্ত হয়েছে।")
        else:
            logging.info("কোনো নতুন রেকর্ড পাওয়া যায়নি। PostgreSQL টেবিল আগে থেকেই আপ-টু-ডেট আছে।")

    except Exception as e:
        logging.critical(f"পাইপলাইনে এরর ঘটেছে: {e}", exc_info=True)
    finally:
        logging.info("PostgreSQL ETL প্রক্রিয়া সমাপ্ত।")

if __name__ == "__main__":
    run_pg_production_etl(
        input_file="raw_sales_dirty.csv",
        table_name="production_sales_pg"
    )
