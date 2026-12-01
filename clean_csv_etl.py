import os
import pandas as pd
from sqlalchemy import create_engine

# ফাইলটি না থাকলে আগে তৈরি করে নেওয়া
if not os.path.exists("raw_sales_dirty.csv"):
    import generate_dirty_data  # এটি চালিয়ে ফাইল তৈরি করবে

# ১. Extract: অগোছালো CSV ফাইল পড়া
df = pd.read_csv("raw_sales_dirty.csv")
# ... বাকি কোড আগের মতোই থাকবে

import pandas as pd
from sqlalchemy import create_engine

# ১. Extract: অগোছালো CSV ফাইল পড়া
df = pd.read_csv("raw_sales_dirty.csv")
print("--- ক্লিন করার আগের ডাটা ---")
print(df)

# ২. Transform (ডাটা ক্লিনিং ধাপসমূহ):

# ক. ডুপ্লিকেট রো মুছে ফেলা
df = df.drop_duplicates(subset=["order_id"], keep="first").copy()

# খ. টেক্সট কলামের অতিরিক্ত স্পেস ছাঁটা ও ফরম্যাট ঠিক করা
df["customer_name"] = df["customer_name"].fillna("Unknown Customer").str.strip().str.title()
df["city"] = df["city"].fillna("Unknown").str.strip().str.title()
df["product"] = df["product"].str.strip().str.upper()

# গ. 'price' থেকে কমা (,) সরিয়ে সংখ্যায় (float) রূপান্তর
df["price"] = df["price"].astype(str).str.replace(",", "").astype(float)

# ঘ. 'quantity'-এর মিসিং ভ্যালু ১ ধরা এবং নেগেটিভ সংখ্যাকে পজিটিভ (abs) করা
df["quantity"] = df["quantity"].fillna(1).abs().astype(int)

# ঙ. এলোমেলো তারিখের ফরম্যাটকে স্ট্যান্ডার্ড YYYY-MM-DD ফরম্যাটে আনা
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
# যে তারিখের ফরম্যাট একদমই ভুল (NaT), সেগুলো বাদ দেওয়া
df = df.dropna(subset=["order_date"])

# চ. নতুন কলাম (Total Amount) হিসাব করা
df["total_amount"] = df["price"] * df["quantity"]

print("\n--- ক্লিন করার পরের একদম ঝকঝকে ডাটা ---")
print(df)

# ৩. Load: পরিষ্কার ডাটা SQLite ডাটাবেসের 'clean_sales' টেবিলে সেভ করা
engine = create_engine("sqlite:///company_data.db")
df.to_sql("clean_sales", con=engine, if_exists="replace", index=False)
print("\nসফল! পরিষ্কার করা ডাটা SQL ডাটাবেসের 'clean_sales' টেবিলে সেভ হয়েছে।")