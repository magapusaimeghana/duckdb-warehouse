DuckDB Mini Data Warehouse Project

This project demonstrates how to build a local analytical data warehouse using DuckDB, following a complete ETL + Star Schema + Parquet Optimization + Benchmarking workflow.
The goal is to show how modern data engineering pipelines transform raw CSV files into optimized analytical datasets.

Project Overview

The project ingests large raw CSV datasets (customers, products, stores, sales), cleans and transforms them inside DuckDB, and builds a star schema consisting of:

Fact Table: fact_sales

Dimension Tables:

dim_customers

dim_products

dim_stores

Once the star schema is created, each table is exported as Parquet files for faster analytical performance.
Finally, benchmarking compares query execution time between CSV-based queries and Parquet-based warehouse queries.

Data Model (Star Schema)
Fact Table: fact_sales

Contains transactional metrics:

order_id

order_date

customer_id (FK)

product_id (FK)

store_id (FK)

quantity

unit_price

total_amount

Dimension Tables
dim_customers

Describes each customer:

customer_id

customer_name

customer_segment

dim_products

Describes each product:

product_id

product_name

category

dim_stores

Describes each store:

store_id

store_name

region

Analytical Queries Included

Three analytical SQL queries are included to demonstrate typical business questions:

Top 5 Selling Products in Each Region

Monthly Revenue by Product Category

Top 10 Customers by Total Spending

These run on both:

raw CSV files

Parquet-based star schema tables

Benchmarking Summary

Benchmarking measures:

CSV query execution time

Parquet query execution time

Whether results match (they must be identical)

A Markdown table (performance_report.md) summarizes performance improvements.
Parquet queries show massive speedups due to:

columnar storage

reduced I/O

type-stable, compressed format