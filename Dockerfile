FROM python:3.12-slim

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1   \\Prevents .pyc files (clean container)
ENV PYTHONUNBUFFERED=1     \\ Logs print immediately
ENV DJANGO_SETTINGS_MODULE=todolist.settings   \\  Tells Django which settings to use

# Set working directory
WORKDIR /app 

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \   \\What is GCC? GCC = GNU Compiler Collection It compiles C/C++ code. \\ required to compile some Python packages
    libpq-dev \  \\ needed for PostgreSQL (psycopg2)
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment (fix for PEP 668)
RUN python -m venv /opt/venv 
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements first (for caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt
   # here --no-cache-dir used for remove temporary files and package caches after installation to reduce image size
# Copy project files
COPY todolist/ .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app

USER app

# Expose port
EXPOSE 8000

# Run Django with Gunicorn
CMD ["gunicorn", "todolist.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]