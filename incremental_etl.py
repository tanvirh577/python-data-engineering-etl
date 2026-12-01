import logging
import os
import pandas as pd
from sqlalchemy import create_engine, inspect

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("pipeline.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def run_incremental_etl(input_file, db_url, table_name):
    logging.info("==========================================")
    logging.info("ইনক্রিমেন্টাল ETL পাইপলাইন চালু হচ্ছে...")

    try:
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"ইনপুট ফাইলটি পাওয়া যায়নি: '{input_file}'")

        # ১. Extract & Transform
        df = pd.read_csv(input_file)
        df = df.drop_duplicates(subset=["order_id"], keep="first").copy()
        df["customer_name"] = df["customer_name"].fillna("Unknown Customer").str.strip().str.title()
        df["city"] = df["city"].fillna("Unknown").str.strip().str.title()
        df["product"] = df["product"].str.strip().str.upper()
        df["price"] = df["price"].astype(str).str.replace(",", "").astype(float)
        df["quantity"] = df["quantity"].fillna(1).abs().astype(int)
        df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
        df = df.dropna(subset=["order_date"])
        df["total_amount"] = df["price"] * df["quantity"]

        # ২. Incremental Check (ডাটাবেসে আগে থেকে থাকা ID চেক করা)
        engine = create_engine(db_url)
        inspector = inspect(engine)

        if inspector.has_table(table_name):
            # ডাটাবেস থেকে শুধু বিদ্যমান order_id গুলো আনা
            existing_ids_df = pd.read_sql(f"SELECT order_id FROM {table_name}", con=engine)
            existing_ids = set(existing_ids_df["order_id"])

            # শুধুমাত্র নতুন order_id গুলো ফিল্টার করা
            new_df = df[~df["order_id"].isin(existing_ids)].copy()
        else:
            new_df = df.copy()

        # ৩. Load (শুধুমাত্র নতুন ডাটা Append করা)
        if not new_df.empty:
            new_df.to_sql(table_name, con=engine, if_exists="append", index=False)
            logging.info(f"সফল: {len(new_df)} টি নতুন রেকর্ড '{table_name}' টেবিলে যুক্ত (Append) হয়েছে।")
        else:
            logging.info("কোনো নতুন রেকর্ড পাওয়া যায়নি। ডাটাবেস আগে থেকেই আপ-টু-ডেট আছে।")

    except Exception as e:
        logging.critical(f"এরর ঘটেছে: {e}", exc_info=True)

if __name__ == "__main__":
    run_incremental_etl(
        input_file="raw_sales_dirty.csv",
        db_url="sqlite:///company_data.db",
        table_name="incremental_sales"
    )
