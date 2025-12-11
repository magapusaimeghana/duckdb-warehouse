import time
import duckdb

DB_FILE = "warehouse.duckdb"

QUERIES = {
    "top_5_products_per_region": """
        SELECT
            dim_stores.region,
            dim_products.product_name,
            SUM(fact_sales.total_amount) AS total_revenue,
            ROW_NUMBER() OVER (
                PARTITION BY dim_stores.region
                ORDER BY SUM(fact_sales.total_amount) DESC
            ) AS rn
        FROM fact_sales
        JOIN dim_products ON fact_sales.product_id = dim_products.product_id
        JOIN dim_stores ON fact_sales.store_id = dim_stores.store_id
        GROUP BY dim_stores.region, dim_products.product_name
        QUALIFY rn <= 5;
    """,

    "monthly_revenue_by_category": """
        SELECT
            DATE_TRUNC('month', fact_sales.order_date) AS month,
            dim_products.category,
            SUM(fact_sales.total_amount) AS total_revenue
        FROM fact_sales
        JOIN dim_products ON fact_sales.product_id = dim_products.product_id
        GROUP BY month, dim_products.category
        ORDER BY month, total_revenue DESC;
    """,

    "top_10_customers_by_spend": """
        SELECT
            dim_customers.customer_name,
            dim_customers.customer_segment,
            SUM(fact_sales.total_amount) AS total_spent
        FROM fact_sales
        JOIN dim_customers ON fact_sales.customer_id = dim_customers.customer_id
        GROUP BY dim_customers.customer_name, dim_customers.customer_segment
        ORDER BY total_spent DESC
        LIMIT 10;
    """,
}


def run_query(conn, query: str):
    start = time.perf_counter()
    result = conn.execute(query).fetchdf()
    end = time.perf_counter()
    return result, (end - start)


def benchmark():
    conn = duckdb.connect(DB_FILE)
    results = []

    for name, parquet_query in QUERIES.items():
        print(f"\n=== Benchmarking: {name} ===")

        # CSV VERSION — clean, no alias conflicts
        csv_query = f"""
            WITH sales AS (
                SELECT
                    CAST(order_id AS INTEGER) AS order_id,
                    TRY_CAST(order_date AS DATE) AS order_date,
                    CAST(customer_id AS INTEGER) AS customer_id,
                    CAST(product_id AS INTEGER) AS product_id,
                    CAST(store_id AS INTEGER) AS store_id,
                    CAST(quantity AS INTEGER) AS quantity,
                    CAST(unit_price AS DOUBLE) AS unit_price,
                    quantity * unit_price AS total_amount
                FROM read_csv_auto('data/raw/sales.csv', header=True)
            ),
            products AS (
                SELECT
                    CAST(product_id AS INTEGER) AS product_id,
                    product_name,
                    category
                FROM read_csv_auto('data/raw/products.csv', header=True)
            ),
            stores AS (
                SELECT
                    CAST(store_id AS INTEGER) AS store_id,
                    store_name,
                    region
                FROM read_csv_auto('data/raw/stores.csv', header=True)
            ),
            customers AS (
                SELECT
                    CAST(customer_id AS INTEGER) AS customer_id,
                    customer_name,
                    customer_segment
                FROM read_csv_auto('data/raw/customers.csv', header=True)
            )
            {parquet_query.replace("fact_sales", "sales")
                          .replace("dim_products", "products")
                          .replace("dim_stores", "stores")
                          .replace("dim_customers", "customers")}
        """

        csv_result, csv_time = run_query(conn, csv_query)

        # PARQUET VERSION
        parquet_result, parquet_time = run_query(conn, parquet_query)

        # compare output
        try:
            identical = csv_result.equals(parquet_result)
        except:
            identical = False

        results.append((name, csv_time, parquet_time, identical))

        print(f"CSV time:     {csv_time:.4f} s")
        print(f"Parquet time: {parquet_time:.4f} s")
        print(f"Results identical? {identical}")

    conn.close()

    # summary table
    print("\n\n### Benchmark Results")
    print("| Query | CSV Time (s) | Parquet Time (s) | Identical Results? |")
    print("|-------|--------------|------------------|---------------------|")
    for name, csv_time, parquet_time, identical in results:
        print(f"| {name} | {csv_time:.4f} | {parquet_time:.4f} | {identical} |")


if __name__ == "__main__":
    benchmark()
