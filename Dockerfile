FROM python:3.12-slim

LABEL maintainer="Strix Enhanced <strix@example.com>"
LABEL description="Strix Enhanced - AI Security Testing Platform with Adversarial Poetry"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    redis-tools \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install --no-cache-dir poetry==1.7.1

# Copy dependency files
COPY pyproject.toml poetry.lock ./

# Install Python dependencies (without dev dependencies)
RUN poetry config virtualenvs.create false \
    && poetry install --no-dev --no-interaction --no-ansi

# Copy application code
COPY strix ./strix
COPY README_ENHANCED.md ./

# Create directory for scan results
RUN mkdir -p /app/strix_runs

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Run the application
CMD ["uvicorn", "strix.interface.api_server:app", "--host", "0.0.0.0", "--port", "8080"]
