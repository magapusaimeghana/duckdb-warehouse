import duckdb
from pathlib import Path

DATA_DIR = Path("data/raw")
OUTPUT_DIR = Path("output")
DB_FILE = "warehouse.duckdb"


def init_db():
    conn = duckdb.connect(DB_FILE)
    return conn


def create_staging_tables(conn):

    # ---- customers ----
    conn.execute("""
        CREATE OR REPLACE TABLE stg_customers AS
        SELECT
            CAST(customer_id AS INTEGER) AS customer_id,
            customer_name::VARCHAR AS customer_name,
            customer_segment::VARCHAR AS customer_segment
        FROM read_csv_auto('data/raw/customers.csv', header=True);
    """)

    # ---- products ---- (REMOVED sub_category)
    conn.execute("""
        CREATE OR REPLACE TABLE stg_products AS
        SELECT
            CAST(product_id AS INTEGER) AS product_id,
            product_name::VARCHAR AS product_name,
            category::VARCHAR AS category
        FROM read_csv_auto('data/raw/products.csv', header=True);
    """)

    # ---- stores ---- (REMOVED city, location)
    conn.execute("""
        CREATE OR REPLACE TABLE stg_stores AS
        SELECT
            CAST(store_id AS INTEGER) AS store_id,
            store_name::VARCHAR AS store_name,
            region::VARCHAR AS region
        FROM read_csv_auto('data/raw/stores.csv', header=True);
    """)

    # ---- sales ----
    conn.execute("""
        CREATE OR REPLACE TABLE stg_sales AS
        SELECT
            CAST(order_id AS INTEGER) AS order_id,
            TRY_CAST(order_date AS DATE) AS order_date,
            CAST(customer_id AS INTEGER) AS customer_id,
            CAST(product_id AS INTEGER) AS product_id,
            CAST(store_id AS INTEGER) AS store_id,
            CAST(quantity AS INTEGER) AS quantity,
            CAST(unit_price AS DOUBLE) AS unit_price
        FROM read_csv_auto('data/raw/sales.csv', header=True);
    """)


def create_dimensions(conn):

    conn.execute("""
        CREATE OR REPLACE TABLE dim_customers AS
        SELECT DISTINCT
            customer_id,
            customer_name,
            customer_segment
        FROM stg_customers
        WHERE customer_id IS NOT NULL;
    """)

    conn.execute("""
        CREATE OR REPLACE TABLE dim_products AS
        SELECT DISTINCT
            product_id,
            product_name,
            category
        FROM stg_products
        WHERE product_id IS NOT NULL;
    """)

    conn.execute("""
        CREATE OR REPLACE TABLE dim_stores AS
        SELECT DISTINCT
            store_id,
            store_name,
            region
        FROM stg_stores
        WHERE store_id IS NOT NULL;
    """)


def create_fact_table(conn):
    conn.execute("""
        CREATE OR REPLACE TABLE fact_sales AS
        SELECT
            s.order_id,
            s.order_date,
            s.customer_id,
            s.product_id,
            s.store_id,
            s.quantity,
            s.unit_price,
            (s.quantity * s.unit_price) AS total_amount
        FROM stg_sales s
        JOIN dim_customers c USING (customer_id)
        JOIN dim_products p USING (product_id)
        JOIN dim_stores st USING (store_id);
    """)


def export_to_parquet(conn):

    OUTPUT_DIR.mkdir(exist_ok=True)

    conn.execute("""
        COPY dim_customers TO 'output/dim_customers.parquet' (FORMAT 'parquet');
    """)

    conn.execute("""
        COPY dim_products TO 'output/dim_products.parquet' (FORMAT 'parquet');
    """)

    conn.execute("""
        COPY dim_stores TO 'output/dim_stores.parquet' (FORMAT 'parquet');
    """)

    # Add order_year column for partitioning
    conn.execute("ALTER TABLE fact_sales ADD COLUMN order_year INTEGER;")
    conn.execute("UPDATE fact_sales SET order_year = EXTRACT(YEAR FROM order_date);")

    conn.execute("""
        COPY fact_sales
        TO 'output/fact_sales.parquet'
        (FORMAT 'parquet', PARTITION_BY (order_year));
    """)


def main():
    conn = init_db()
    create_staging_tables(conn)
    create_dimensions(conn)
    create_fact_table(conn)
    export_to_parquet(conn)
    conn.close()


if __name__ == "__main__":
    main()
