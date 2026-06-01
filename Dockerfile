FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    # WeasyPrint dependencies
    python3-pip python3-cffi python3-brotli libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements or pyproject.toml
COPY pyproject.toml .
RUN pip install --no-cache-dir .

# Copy source code
COPY . .

# Set environment variables
ENV PYTHONPATH=/app

# Default command (can be overridden)
CMD ["python", "src/bot/main.py"]
