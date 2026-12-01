import os
import time
from dotenv import load_dotenv
import numpy as np
import polars as pl

# .env ফাইল থেকে ডাটাবেসের পাসওয়ার্ড ও তথ্য লোড করা
load_dotenv()

# ১. ১০ লক্ষ (1 Million) রো-এর স্যাম্পল বিগ ডাটা তৈরি ও CSV সেভ
print("১০ লক্ষ রো-এর বিগ ডাটা ফাইল তৈরি হচ্ছে...")
num_rows = 1_000_000
np.random.seed(42)

raw_df = pl.DataFrame({
    "order_id": np.arange(1, num_rows + 1),
    "city": np.random.choice(["Dhaka", "Chittagong", "Sylhet", "Rajshahi", "Khulna"], num_rows),
    "category": np.random.choice(["Electronics", "Clothing", "Groceries", "Furniture"], num_rows),
    "price": np.random.uniform(500, 50000, num_rows).round(2),
    "quantity": np.random.randint(1, 10, num_rows)
})

file_name = "big_sales_1m.csv"
raw_df.write_csv(file_name)
print(f"সফল! '{file_name}' ফাইলটি তৈরি হয়েছে।\n")

# ২. Polars Lazy API দিয়ে সুপার-ফাস্ট প্রসেসিং শুরু
start_time = time.time()

lazy_pipeline = (
    pl.scan_csv(file_name)
    .filter(pl.col("quantity") >= 2)
    .with_columns([
        (pl.col("price") * pl.col("quantity")).alias("total_revenue"),
        pl.col("city").str.to_uppercase().alias("city_upper")
    ])
    .group_by(["city_upper", "category"])
    .agg([
        pl.len().alias("total_orders"),
        pl.col("total_revenue").sum().round(2).alias("net_revenue")
    ])
    .sort("net_revenue", descending=True)
)

result_df = lazy_pipeline.collect()

end_time = time.time()
print("--- Polars অ্যানালিটিক্যাল রিপোর্ট (Top 10) ---")
print(result_df.head(10))
print(f"\nসময় লেগেছে মাত্র: {end_time - start_time:.4f} সেকেন্ড!")

# ৩. Polars DataFrame-কে সরাসরি PostgreSQL ডাটাবেসে সেভ করা
db_url = (
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

result_df.write_database(
    table_name="polars_city_summary",
    connection=db_url,
    if_table_exists="replace"
)
print("সফল! অ্যানালিটিক্যাল রিপোর্টটি PostgreSQL-এর 'polars_city_summary' টেবিলে সেভ হয়েছে।")
