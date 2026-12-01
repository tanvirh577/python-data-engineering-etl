# End-to-End Python Data Engineering ETL Pipeline

A comprehensive, production-grade **ETL (Extract, Transform, Load)** data engineering repository built with Python, Pandas, and SQLAlchemy, showcasing progressive workflows from basic ingestion to automated dirty CSV cleaning and SQLite loading.

## 📌 Project Architecture & Pipelines

This repository features modular ETL pipelines for real-world scenarios:
1. **Production-Grade Dirty Data Pipeline (`production_etl.py`):** Extracts raw sales data, transforms and deduplicates records, handles nulls and date parsing, loads into SQLite (`company_data.db`), and maintains structured logging (`pipeline.log`).
2. **CSV Cleaning Prototype (`clean_csv_etl.py` & `generate_dirty_data.py`):** Generates synthetic dirty e-commerce data and demonstrates Pandas cleaning methods.
3. **JSON-to-SQL Pipeline (`etl_to_sql.py`):** Ingests structured JSON/dictionary data into SQLite and runs analytical `GROUP BY` SQL queries.

## 🛠️ Tech Stack & Structure

- **Core Stack:** Python 3.x, Pandas, SQLite, SQLAlchemy, Git & GitHub.
- **Key Files:** `production_etl.py`, `clean_csv_etl.py`, `generate_dirty_data.py`, `etl_to_sql.py`, `test_etl.py`, `requirements.txt`, `.gitignore`, and `README.md`.

## 🚀 How to Run Locally

1. **Clone & Setup Environment:**
   ```bash
   git clone https://github.com
   cd python-data-engineering-etl
   python -m venv venv
   # On Windows: venv\Scripts\activate | On Mac/Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Execute Pipeline:**
   ```bash
   python generate_dirty_data.py
   python production_etl.py
   ```

## 📊 Sample Logs & Future Roadmap

Execution generates structured logs (`pipeline.log`) confirming extraction, transformation, and database loading steps. Future plans include incremental loading (`upsert`), cron/Task Scheduler automation, and PostgreSQL migration.
