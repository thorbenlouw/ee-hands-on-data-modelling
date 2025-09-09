# Use Python 3.12 slim image as base
FROM python:3.12-slim

# Set environment variables to prevent pip warnings
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_ROOT_USER_ACTION=ignore

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user
RUN groupadd --gid 1000 vscode \
    && useradd --uid 1000 --gid vscode --shell /bin/bash --create-home vscode

# Upgrade pip to latest version as root (this is safe and necessary)
RUN pip install --upgrade pip

# Switch to non-root user
USER vscode

# Install uv using the recommended method (avoids root user warnings)
RUN pip install --user uv

# Add user's local bin to PATH
ENV PATH="/home/vscode/.local/bin:${PATH}"

# Set working directory
WORKDIR /workspaces/hands-on-data-modelling

# Copy project files
COPY --chown=vscode:vscode . .

# Set default command
CMD ["/bin/bash"]
