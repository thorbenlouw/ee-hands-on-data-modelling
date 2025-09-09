# AI Agent Guidelines

This document provides context and guidelines for AI agents working on this data modelling project.

## Project Context

This is a hands-on data modelling session focused on:
- **Dimensional Data Modelling**: Star schema, fact tables, dimension tables
- **ETL Pipeline Development**: Extract, Transform, Load processes
- **Technology Stack**: DuckDB, dbt, SQL
- **AI-Assisted Development**: Using AI tools to accelerate data engineering

## Key Concepts

### Dimensional Modelling
- **Fact Tables**: Contain measurable, quantitative data (sales, orders, events)
- **Dimension Tables**: Contain descriptive attributes (customers, products, dates)
- **Star Schema**: Central fact table surrounded by dimension tables
- **Grain**: Level of detail in fact tables (transaction-level, daily, etc.)

### ETL Patterns
- **Extract**: Pull data from source systems
- **Transform**: Clean, validate, and reshape data
- **Load**: Insert data into target data warehouse

## AI Agent Guidelines

### Code Generation
- Generate SQL that follows dimensional modelling best practices
- Use clear, descriptive naming conventions
- Include comments explaining business logic
- Follow dbt conventions and patterns

### Data Model Design
- Always consider the business question being answered
- Design for query performance and usability
- Ensure proper grain definition
- Include appropriate surrogate keys

### ETL Development
- Make transformations idempotent and testable
- Include data quality checks
- Handle edge cases and data anomalies
- Document data lineage and dependencies

### Documentation
- Explain the "why" behind design decisions
- Document data sources and transformations
- Include examples of expected outputs
- Provide clear setup and usage instructions

## Common Patterns

### dbt Models
```sql
-- Staging models: Clean and standardize raw data
-- Intermediate models: Business logic and transformations
-- Marts: Final dimensional models for consumption
```

### DuckDB Specifics
- Use DuckDB's analytical functions effectively
- Leverage DuckDB's performance optimizations
- Consider DuckDB's SQL dialect differences

## Quality Standards
- All SQL should be formatted consistently
- Include appropriate tests for data quality
- Follow naming conventions (snake_case for tables/columns)
- Ensure code is maintainable and well-documented
