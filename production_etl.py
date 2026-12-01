import logging
import os
import pandas as pd
from sqlalchemy import create_engine

# ১. লগিং কনফিগারেশন সেটআপ (টার্মিনাল এবং 'pipeline.log' ফাইলে একসাথে রেকর্ড হবে)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("pipeline.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def run_etl_pipeline(input_file, db_url, table_name):
    logging.info("==========================================")
    logging.info("ETL পাইপলাইন চালু হচ্ছে...")

    try:
        # ধাপ ১: Extract (ফাইল চেক ও ডাটা পড়া)
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"ইনপুট ফাইলটি পাওয়া যায়নি: '{input_file}'")

        df = pd.read_csv(input_file)
        initial_rows = len(df)
        logging.info(f"Extract সফল: '{input_file}' থেকে মোট {initial_rows} টি রো পড়া হয়েছে।")

        # ধাপ ২: Transform (ডাটা ক্লিনিং ও রূপান্তর)
        logging.info("Transform ধাপ শুরু হচ্ছে...")

        # ডুপ্লিকেট বাদ দেওয়া
        df = df.drop_duplicates(subset=["order_id"], keep="first").copy()

        # টেক্সট ফরম্যাটিং ও মিসিং ভ্যালু হ্যান্ডলিং
        df["customer_name"] = df["customer_name"].fillna("Unknown Customer").str.strip().str.title()
        df["city"] = df["city"].fillna("Unknown").str.strip().str.title()
        df["product"] = df["product"].str.strip().str.upper()

        # সংখ্যায় রূপান্তর
        df["price"] = df["price"].astype(str).str.replace(",", "").astype(float)
        df["quantity"] = df["quantity"].fillna(1).abs().astype(int)

        # তারিখ ঠিক করা এবং ভুল তারিখ বাদ দেওয়া
        df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
        invalid_dates = df["order_date"].isna().sum()
        if invalid_dates > 0:
            logging.warning(f"সতর্কতা: ভুল তারিখের কারণে {invalid_dates} টি রো বাদ দেওয়া হয়েছে।")
        
        df = df.dropna(subset=["order_date"])
        df["total_amount"] = df["price"] * df["quantity"]

        final_rows = len(df)
        logging.info(f"Transform সফল: ক্লিনিং শেষে {final_rows} টি বিশুদ্ধ রো প্রস্তুত।")

        # ধাপ ৩: Load (SQL ডাটাবেসে সেভ করা)
        logging.info(f"Load ধাপ শুরু: ডাটাবেসের '{table_name}' টেবিলে ডাটা পাঠানো হচ্ছে...")
        engine = create_engine(db_url)
        df.to_sql(table_name, con=engine, if_exists="replace", index=False)
        logging.info(f"Load সফল: {final_rows} টি রো সফলভাবে '{table_name}' টেবিলে সেভ হয়েছে।")

    except FileNotFoundError as fnf_err:
        logging.error(f"ফাইল এরর: {fnf_err}")
    except KeyError as key_err:
        logging.error(f"কলাম এরর: ফাইলে প্রয়োজনীয় কলাম পাওয়া যায়নি - {key_err}")
    except Exception as e:
        logging.critical(f"অপ্রত্যাশিত এরর ঘটেছে: {e}", exc_info=True)
    finally:
        logging.info("ETL পাইপলাইন প্রক্রিয়া সমাপ্ত।")

if __name__ == "__main__":
    # পাইপলাইন রান করা
    run_etl_pipeline(
        input_file="raw_sales_dirty.csv",
        db_url="sqlite:///company_data.db",
        table_name="production_sales"
    )