# About DuckDB

## What is DuckDB?

DuckDB is an in-process analytical database designed for analytical workloads. It's embedded directly into your application, requiring no separate server process, making it perfect for data analysis and ETL workflows.

## Key Features

### Embedded Database
- **No server required**: Runs as a library within your application
- **Zero configuration**: No setup or administration needed
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Lightweight**: Small footprint, fast startup

### Analytical Performance
- **Columnar storage**: Optimised for analytical queries
- **Vectorised execution**: Processes data in batches for speed
- **Parallel processing**: Utilises multiple CPU cores
- **Memory efficient**: Handles datasets larger than RAM

### SQL Compatibility
- **Standard SQL**: Supports most SQL-92 features
- **Analytical functions**: Window functions, aggregations, joins
- **Extensions**: Additional functionality via extensions
- **Multiple formats**: Read/write CSV, Parquet, JSON, and more

## DuckDB in Our Project

### Database Location
```
data/analytics.duckdb
```

### Schema Structure
- **raw**: Raw data from source systems
- **staging**: Cleaned and standardised data
- **marts**: Final dimensional models

### Usage Examples

```bash
# Start DuckDB CLI
uv run duckdb data/analytics.duckdb

# Or run SQL directly
uv run duckdb data/analytics.duckdb -c "SELECT * FROM information_schema.tables;"
```

### Python Integration
```python
import duckdb

# Connect to database
conn = duckdb.connect('data/analytics.duckdb')

# Execute queries
result = conn.execute("SELECT * FROM raw.customers LIMIT 10").fetchall()

# Close connection
conn.close()
```

## DuckDB vs Traditional Databases

| Feature | DuckDB | PostgreSQL/MySQL |
|---------|--------|------------------|
| Setup | Embedded | Server required |
| Configuration | None | Complex |
| Analytical queries | Optimised | General purpose |
| Data formats | Many | Limited |
| Scalability | Single machine | Distributed |

## Common Operations

### Data Import
```sql
-- Import CSV
COPY raw.customers FROM 'data/raw/customers.csv' (HEADER);

-- Import Parquet
COPY raw.sales FROM 'data/raw/sales.parquet' (FORMAT PARQUET);
```

### Data Export
```sql
-- Export to CSV
COPY marts.daily_sales TO 'data/processed/daily_sales.csv' (HEADER);

-- Export to Parquet
COPY marts.customer_metrics TO 'data/processed/customer_metrics.parquet' (FORMAT PARQUET);
```

### Schema Management
```sql
-- Create schema
CREATE SCHEMA IF NOT EXISTS staging;

-- Show schemas
SHOW SCHEMAS;

-- Show tables
SHOW TABLES;
```

## Performance Tips

### Query Optimization
- Use appropriate data types
- Create indexes for frequently queried columns
- Use LIMIT for exploratory queries
- Leverage DuckDB's analytical functions

### Memory Management
- Use streaming for large datasets
- Consider partitioning for very large tables
- Monitor memory usage with `PRAGMA memory_usage`

### File Formats
- Prefer Parquet for analytical workloads
- Use CSV for simple data exchange
- Consider compression for storage efficiency

## Extensions

DuckDB supports extensions for additional functionality:

```sql
-- Install extension
INSTALL spatial;

-- Load extension
LOAD spatial;

-- Use extension functions
SELECT ST_Point(1, 2);
```

## Integration with dbt

DuckDB works seamlessly with dbt through the dbt-duckdb adapter:

- **Fast queries**: Leverages DuckDB's analytical performance
- **File support**: Direct access to CSV, Parquet, and other formats
- **No server**: Embedded database for development and testing
- **Cross-platform**: Consistent experience across operating systems
