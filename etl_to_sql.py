import pandas as pd
from sqlalchemy import create_engine

# ১. Extract: লোকাল স্যাম্পল ডাটা (বাস্তব ই-কমার্স সেলস ডাটার মতো)
raw_data = [
    {"order_id": 101, "product": "Laptop", "category": "Electronics", "price": 75000, "quantity": 1},
    {"order_id": 102, "product": "Mouse", "category": "Accessories", "price": 1200, "quantity": 2},
    {"order_id": 103, "product": "Keyboard", "category": "Accessories", "price": 2500, "quantity": 1},
    {"order_id": 104, "product": "Monitor", "category": "Electronics", "price": 18000, "quantity": 2},
    {"order_id": 105, "product": "Headphone", "category": "Accessories", "price": 3000, "quantity": 3}
]

# ২. Transform: ডাটা প্রসেসিং ও নতুন কলাম (Total Price) তৈরি
df = pd.DataFrame(raw_data)
df["total_amount"] = df["price"] * df["quantity"]
df["product"] = df["product"].str.upper()

print("প্রসেস করা ডাটা:")
print(df)

# ৩. Load: SQLite ডাটাবেসে সেভ করা
engine = create_engine("sqlite:///company_data.db")
df.to_sql("sales", con=engine, if_exists="replace", index=False)
print("\nসফল! ডাটা SQL ডাটাবেসের 'sales' টেবিলে সেভ হয়েছে।")

# ৪. Verify: SQL কুয়েরি চালিয়ে ডাটাবেস থেকে রিপোর্ট বের করা
print("\nSQL কুয়েরি রেজাল্ট (ক্যাটাগরি অনুযায়ী মোট বিক্রি):")
query = """
SELECT category, SUM(total_amount) as total_revenue 
FROM sales 
GROUP BY category
"""
report_df = pd.read_sql(query, con=engine)
print(report_df)
