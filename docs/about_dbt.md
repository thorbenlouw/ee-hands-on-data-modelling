# About dbt (Data Build Tool)

## What is dbt?

dbt (data build tool) is a command-line tool that enables data analysts and engineers to transform data in their warehouse by simply writing SQL select statements. It's designed to make data transformation more accessible and maintainable.

## Key Concepts

### Models
- **Staging models**: Clean and standardise raw data
- **Intermediate models**: Business logic and transformations
- **Marts**: Final dimensional models for consumption

### Materialisation Strategies
- **Table**: Creates a physical table (for large, frequently queried data)
- **View**: Creates a database view (for smaller, frequently changing data)
- **Incremental**: Only processes new or changed data
- **Ephemeral**: Used as a CTE, not materialised

### Project Structure
```
models/
├── staging/          # Clean raw data
├── intermediate/     # Business logic
└── marts/           # Final models
tests/               # Data quality tests
macros/              # Reusable SQL functions
seeds/               # Reference data
```

## dbt Commands

```bash
# Install dependencies
uv run dbt deps

# Run all models
uv run dbt run

# Run specific model
uv run dbt run --select model_name

# Test data quality
uv run dbt test

# Generate documentation
uv run dbt docs generate
uv run dbt docs serve

# Debug connection
uv run dbt debug
```

## SQLFluff Integration

SQLFluff is a SQL linter that ensures consistent, readable SQL code across your dbt project.

### Configuration
Our project uses SQLFluff with DuckDB dialect and custom rules:

```toml
[tool.sqlfluff]
dialect = "duckdb"
templater = "jinja"
sql_file_exts = [".sql", ".sql.j2", ".j2.sql"]
exclude_rules = [
    "L003",  # Indentation consistency
    "L016",  # Line length (handled by formatter)
    "L036",  # Select targets formatting
]
```

### SQLFluff Commands
```bash
# Lint all SQL files
uv run sqlfluff lint models/

# Fix auto-fixable issues
uv run sqlfluff fix models/

# Lint specific file
uv run sqlfluff lint models/staging/stg_customers.sql

# Parse and validate SQL
uv run sqlfluff parse models/
```

### Benefits
- **Consistency**: Enforces coding standards across the team
- **Quality**: Catches common SQL errors and anti-patterns
- **Readability**: Ensures SQL is properly formatted
- **Maintainability**: Makes code easier to review and modify

## Best Practices

### Model Design
- Use descriptive, consistent naming conventions
- Include proper documentation and tests
- Keep models focused on single business concepts
- Use appropriate materialisation strategies

### SQL Quality
- Write readable, well-formatted SQL
- Use meaningful aliases and comments
- Avoid complex nested queries when possible
- Test data quality with dbt tests

### Documentation
- Document all models with descriptions
- Include column descriptions and tests
- Use dbt docs to generate data lineage
- Keep documentation up to date
