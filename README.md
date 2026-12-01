# Python Data Engineering ETL Pipeline

A foundational end-to-end **ETL (Extract, Transform, Load)** data pipeline built with Python, Pandas, and SQLAlchemy. This project demonstrates how raw data is extracted, cleaned, transformed, and loaded into a relational SQL database (SQLite) for analytical querying.

## 📌 Project Overview

- **Extract:** Ingests raw structured data (JSON/dictionary format) into the pipeline.
- **Transform:** Cleans data, standardizes string formatting, selects relevant attributes, and computes derived metrics (such as `total_amount`) using **Pandas**.
- **Load:** Persists transformed records into a local **SQLite** database (`company_data.db`) via **SQLAlchemy** ORM/Core.
- **Query & Verify:** Executes SQL aggregation queries (`GROUP BY`) directly against the database to validate data integrity and generate summary reports.

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **Data Manipulation:** Pandas
- **Database & ORM:** SQLite, SQLAlchemy
- **Version Control:** Git & GitHub

## 📂 Project Structure

```text
python-data-engineering-etl/
├── etl_to_sql.py        # Main ETL script loading transformed data into SQLite
├── test_etl.py          # Initial ETL test script exporting data to CSV
├── requirements.txt     # Python dependencies list
├── .gitignore           # Excludes virtual environment, raw data, and local DB files
└── README.md            # Project documentation
```

## 🚀 How to Run Locally

Follow these steps to set up and run the pipeline on your local machine:

### 1. Clone the Repository
```bash
git clone https://github.com
cd python-data-engineering-etl
```

### 2. Create and Activate a Virtual Environment
**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Execute the ETL Pipeline
```bash
python etl_to_sql.py
```

## 📊 Sample Output

Running `etl_to_sql.py` creates `company_data.db`, populates the `sales` table, and outputs a category-wise revenue summary:

```text
      category  total_revenue
0  Accessories          13900
1  Electronics         111000
```

## 🔮 Future Improvements
- Implement incremental loading (upsert) to avoid duplicate records on scheduled runs.
- Migrate database target from SQLite to PostgreSQL.
- Add automated logging and error handling.
