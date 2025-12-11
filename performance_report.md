# Performance Report

## Benchmark Results

| Query | CSV Time (s) | Parquet Time (s) | Identical Results? |
|-------|--------------|------------------|---------------------|
| top_5_products_per_region | 4.3640 | 0.0325 | True |
| monthly_revenue_by_category | 0.1142 | 0.0089 | True |
| top_10_customers_by_spend | 0.1086 | 0.0054 | True |

## Analysis

### Performance Comparison
Across all queries, **Parquet is significantly faster** than CSV:

- **CSV Time** involves reading full text rows + parsing + casting  
- **Parquet Time** is extremely short because:
  - Parquet is **columnar**, loading only needed columns  
  - DuckDB performs **vectorized scans**  
  - No string parsing — data types already encoded  
  - Compression reduces disk reading  

### Speedup Summary
| Query | Speedup |
|-------|---------|
| top_5_products_per_region | ~134× faster |
| monthly_revenue_by_category | ~12× faster |
| top_10_customers_by_spend | ~20× faster |

### Conclusion
The Parquet-based star schema dramatically improves analytical query performance.  
This confirms that **columnar storage + DuckDB** is ideal for analytical workloads.
