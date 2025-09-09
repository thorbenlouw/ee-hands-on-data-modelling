#!/bin/bash

# Database Setup Script
echo "🦆 Setting up DuckDB database..."

# Create a basic DuckDB database
uv run duckdb data/analytics.duckdb << EOF
-- Create a sample schema for the data modelling session
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS marts;

-- Display available schemas
SHOW SCHEMAS;
EOF

echo "✅ DuckDB database setup complete!"
echo "Database location: data/analytics.duckdb"
echo "Schemas created: raw, staging, marts"
