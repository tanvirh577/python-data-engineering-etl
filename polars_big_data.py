import time
import numpy as np
import polars as pl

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

# scan_csv() ফাইলটি RAM-এ লোড না করেই Lazy প্ল্যান তৈরি করে
lazy_pipeline = (
    pl.scan_csv(file_name)
    # ক. ফিল্টার: শুধুমাত্র ২ বা তার বেশি কোয়ান্টিটির অর্ডার নেওয়া
    .filter(pl.col("quantity") >= 2)
    # খ. ট্রান্সফরম: নতুন কলাম (total_revenue) ও শহর বড় হাতের অক্ষরে করা
    .with_columns([
        (pl.col("price") * pl.col("quantity")).alias("total_revenue"),
        pl.col("city").str.to_uppercase().alias("city_upper")
    ])
    # গ. অ্যাগ্রিগেশন: শহর ও ক্যাটাগরি অনুযায়ী মোট বিক্রি ও অর্ডার সংখ্যা হিসাব
    .group_by(["city_upper", "category"])
    .agg([
        pl.len().alias("total_orders"),
        pl.col("total_revenue").sum().round(2).alias("net_revenue")
    ])
    # ঘ. সর্টিং: সর্বোচ্চ আয় অনুযায়ী সাজানো
    .sort("net_revenue", descending=True)
)

# .collect() কল করার পর Polars সব CPU কোর ব্যবহার করে একসাথে কাজটি করবে
result_df = lazy_pipeline.collect()

end_time = time.time()
print("--- Polars অ্যানালিটিক্যাল রিপোর্ট (Top 10) ---")
print(result_df.head(10))
print(f"\nসময় লেগেছে মাত্র: {end_time - start_time:.4f} সেকেন্ড!")
