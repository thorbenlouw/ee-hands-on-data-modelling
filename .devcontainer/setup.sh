#!/bin/bash

# Data Modelling Project Setup Script
echo "🚀 Setting up Data Modelling environment..."

# Create necessary directories
mkdir -p data/raw data/processed data/marts
mkdir -p models/staging models/intermediate models/marts
mkdir -p tests macros seeds docs

# Install Python dependencies using uv
echo "📦 Installing Python packages with uv..."
uv sync --dev

echo "✅ Setup complete! Your data modelling environment is ready."
