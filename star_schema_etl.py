import logging
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("pipeline.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def get_postgres_engine():
    url = (
        f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    return create_engine(url)

def build_star_schema(input_file):
    logging.info("==========================================")
    logging.info("Star Schema ডাটা ওয়্যারহাউস পাইপলাইন শুরু হচ্ছে...")

    try:
        # ১. Extract & Clean (আগের নিয়মে অগোছালো ডাটা পরিষ্কার করা)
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

        # ২. Dimension Table 1: dim_customers তৈরি
        dim_customers = df[["customer_name", "city"]].drop_duplicates().reset_index(drop=True)
        dim_customers["customer_id"] = dim_customers.index + 101  # ইউনিক Surrogate Key তৈরি
        dim_customers = dim_customers[["customer_id", "customer_name", "city"]]

        # ৩. Dimension Table 2: dim_products তৈরি
        dim_products = df[["product", "price"]].drop_duplicates(subset=["product"]).reset_index(drop=True)
        dim_products["product_id"] = dim_products.index + 501  # ইউনিক Surrogate Key তৈরি
        dim_products = dim_products.rename(columns={"product": "product_name", "price": "unit_price"})
        dim_products = dim_products[["product_id", "product_name", "unit_price"]]

        # ৪. Fact Table: fact_sales তৈরি (Dimension ID গুলো মূল ডাটার সাথে Join করা)
        fact_df = df.merge(dim_customers, on=["customer_name", "city"], how="left")
        fact_df = fact_df.merge(dim_products, left_on="product", right_on="product_name", how="left")
        
        fact_sales = fact_df[[
            "order_id", "customer_id", "product_id", "order_date", "quantity", "total_amount"
        ]].copy()

        # ৫. Load: তিনটি টেবিলই PostgreSQL-এ লোড করা
        engine = get_postgres_engine()
        
        # আগের টেবিল থাকলে ড্রপ করে নতুন করে রিলেশনসহ তৈরি করা
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE IF EXISTS fact_sales CASCADE;"))
            conn.execute(text("DROP TABLE IF EXISTS dim_customers CASCADE;"))
            conn.execute(text("DROP TABLE IF EXISTS dim_products CASCADE;"))

        dim_customers.to_sql("dim_customers", con=engine, if_exists="replace", index=False)
        dim_products.to_sql("dim_products", con=engine, if_exists="replace", index=False)
        fact_sales.to_sql("fact_sales", con=engine, if_exists="replace", index=False)

        # Primary Key ও Foreign Key কনস্ট্রেইন্ট যুক্ত করা (আসল Star Schema তৈরি)
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE dim_customers ADD PRIMARY KEY (customer_id);"))
            conn.execute(text("ALTER TABLE dim_products ADD PRIMARY KEY (product_id);"))
            conn.execute(text("ALTER TABLE fact_sales ADD PRIMARY KEY (order_id);"))
            conn.execute(text("ALTER TABLE fact_sales ADD FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id);"))
            conn.execute(text("ALTER TABLE fact_sales ADD FOREIGN KEY (product_id) REFERENCES dim_products(product_id);"))

        logging.info("সফল! PostgreSQL-এ 'dim_customers', 'dim_products', এবং 'fact_sales' তৈরি হয়েছে।")

        # ৬. Verify: Star Schema JOIN কুয়েরি চালিয়ে অ্যানালিটিক্যাল রিপোর্ট দেখা
        analytical_query = """
        SELECT 
            c.city,
            p.product_name,
            SUM(f.quantity) AS total_units_sold,
            SUM(f.total_amount) AS total_revenue
        FROM fact_sales f
        JOIN dim_customers c ON f.customer_id = c.customer_id
        JOIN dim_products p ON f.product_id = p.product_id
        GROUP BY c.city, p.product_name
        ORDER BY total_revenue DESC;
        """
        report = pd.read_sql(analytical_query, con=engine)
        print("\n--- Star Schema অ্যানালিটিক্যাল রিপোর্ট ---")
        print(report)

    except Exception as e:
        logging.critical(f"Star Schema তৈরিতে এরর: {e}", exc_info=True)

if __name__ == "__main__":
    build_star_schema("raw_sales_dirty.csv")
