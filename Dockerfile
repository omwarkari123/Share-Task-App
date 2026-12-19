
# Python runtime
FROM python:3.12.11-slim

# Python configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV NLTK_DATA=/usr/local/share/nltk_data

# Working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY todolist/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Download required NLTK datasets
RUN python -m nltk.downloader -d /usr/local/share/nltk_data wordnet \
    && python -m nltk.downloader -d /usr/local/share/nltk_data omw-1.4

# Copy Django application
COPY todolist/ /app/

# Application port
EXPOSE 8000

# Start Django application
CMD ["sh", "-c", "python manage.py migrate && python manage.py collectstatic --noinput && daphne -b 0.0.0.0 -p ${PORT:-8000} todolist.asgi:application"]
