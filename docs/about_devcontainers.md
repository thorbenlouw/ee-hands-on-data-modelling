# About Dev Containers

## What are Dev Containers?

Dev containers (or development containers) are Docker containers configured to provide a complete, reproducible development environment. They encapsulate all dependencies, tools, and configurations needed for a project, ensuring that every developer works with identical setups.

## Benefits for Data Modelling Projects

- **Consistency**: Everyone runs the same versions of DuckDB, dbt, and Python
- **Isolation**: Project dependencies don't conflict with your local environment
- **Reproducibility**: New team members can get up and running instantly
- **Cross-platform**: Works identically on Windows, macOS, and Linux

## Why Dev Containers for LLM Agents?

Running LLM agents within dev containers provides several critical safety advantages:

### Security Isolation
- **Sandboxed execution**: AI tools can only access files within the container
- **Network restrictions**: Prevents unauthorised external connections
- **Resource limits**: Containers can be configured with memory and CPU constraints
- **No host access**: AI agents cannot modify your system files or access sensitive data

### Controlled Environment
- **Predictable tooling**: AI agents work with known, tested versions of tools
- **Limited scope**: Agents can only interact with project-specific files and tools
- **Audit trail**: All container activities can be logged and monitored
- **Easy reset**: If something goes wrong, simply restart the container

### Best Practices
- Always run AI agents in containers for production work
- Use read-only file systems where possible
- Implement proper user permissions within containers
- Regularly update base images for security patches

## Getting Started

1. Install Docker Desktop
2. Install the "Dev Containers" extension in VS Code
3. Open this project in VS Code
4. Use "Dev Containers: Reopen in Container" from the command palette

The container will automatically install DuckDB, dbt, and all necessary dependencies for this data modelling project.
