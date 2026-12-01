# End-to-End Python Data Engineering & Warehousing Pipeline

A comprehensive, production-grade **Data Engineering** repository built with Python, Pandas, Polars, SQLAlchemy, and PostgreSQL. This project demonstrates end-to-end data workflows including big data processing, dirty data cleaning, incremental loading, automation, and Star Schema data warehousing.

## 📌 Key Components & Workflows

1. **High-Speed Big Data Processing:** Uses Rust-based **Polars Lazy API** (`scan_csv`) and **PyArrow** to process over 1,000,000+ rows in ~0.11 seconds.
2. **PostgreSQL Star Schema:** Implements dimensional modeling (`fact_sales`, `dim_customers`, and `dim_products`) with enforced constraints and analytical SQL queries.
3. **Incremental ETL & Security:** Secures credentials via `.env` files and handles incremental data loading (`append`) with duplicate prevention and audit logging (`pipeline.log`).
4. **Data Cleaning & Automation:** Cleans synthetic dirty e-commerce data and automates daily execution via Windows Task Scheduler.

## 🛠️ Tech Stack & Directory Structure

- **Core Tools:** Python 3.x, Polars, Pandas, SQLAlchemy, PostgreSQL, PyArrow, Git & GitHub.
- **Project Files:** Includes pipeline scripts (`polars_big_data.py`, `star_schema_etl.py`, `pg_production_etl.py`, `clean_csv_etl.py`), automation batch files (`run_pipeline.bat`), and dependency lists (`requirements.txt`).
*(Full repository layout and local execution steps can be found in the project's source files).*
