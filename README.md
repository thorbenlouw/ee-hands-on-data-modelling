# Hands-on Data Modelling with AI Tools

This repository contains a hands-on data modelling session focused on developing dimensional data models and ETL pipelines using AI tools. We'll be working with DuckDB, dbt, and SQL to build comprehensive data solutions.

## Overview

This project demonstrates how AI tools can accelerate the development of data models and ETL processes, making data engineering more accessible and efficient.

## Technology Stack

- **DuckDB**: In-process analytical database
- **dbt**: Data transformation tool
- **SQL**: Primary query language
- **AI Tools**: Cursor and other AI assistants for code generation and optimization

## Project Structure

```
├── README.md
├── LICENSE
├── AGENTS.md
├── TODO.md
├── .cursorrules
├── .cursorignore
├── data/              # Raw data files
├── models/            # dbt models
├── tests/             # dbt tests
├── macros/            # dbt macros
├── seeds/             # dbt seeds
└── docs/              # Documentation
```

## Getting Started

### Using Dev Containers (Recommended)

1. Clone this repository
2. Open in VS Code with the "Dev Containers" extension
3. Select "Reopen in Container" when prompted
4. The container will automatically set up the environment
5. Run the setup scripts as needed:
   ```bash
   ./scripts/setup_git.sh    # Configure Git
   ./scripts/setup_db.sh     # Set up DuckDB database
   ```

### Manual Setup

1. Install Python 3.12+ and uv
2. Run `uv sync --dev` to install dependencies
3. Follow the hands-on exercises in the documentation

## Learning Objectives

- Understand dimensional data modelling concepts
- Learn to use AI tools for data model development
- Build ETL pipelines with dbt and DuckDB
- Implement best practices for data engineering

## Setup for Developers

### Prerequisites
- Docker Desktop (for dev containers)
- VS Code with "Dev Containers" extension
- Or Python 3.12+ with uv for manual setup

### Development Environment

This project uses **uv** for fast, reliable Python dependency management:

```bash
# Install dependencies
uv sync --dev

# Run tools
uv run dbt debug
uv run duckdb data/analytics.duckdb
uv run python scripts/your_script.py

# Add new dependencies
uv add package-name
uv add --dev dev-package-name
```

### Git Configuration

Before making commits, configure your Git identity:

```bash
./scripts/setup_git.sh
```

This interactive script will prompt for your name and email, then configure Git globally.

### Database Setup

Initialize the DuckDB database with sample schemas:

```bash
./scripts/setup_db.sh
```

### Dev Container Benefits

- **Consistent environment**: Everyone uses identical tool versions
- **Isolated dependencies**: No conflicts with local Python installations
- **Pre-configured tools**: VS Code extensions and settings ready to go
- **Security**: AI tools run in sandboxed container environment

## Contributing

This is a learning repository. Feel free to experiment and add your own examples!

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.


## Starting Jupyter notebooks

`uv run jupter lab`

open http://127.0.0.1:8888

(token is in the terminal output)