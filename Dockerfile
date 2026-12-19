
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
    libcairo2-dev \
    pkg-config \
    curl \
    unzip \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*


# Copy requirements
COPY todolist/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Create NLTK data directory
RUN mkdir -p /usr/local/share/nltk_data/corpora

# Download WordNet directly without importing NLTK
RUN curl -fL \
    https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip \
    -o /tmp/wordnet.zip \
    && unzip -q /tmp/wordnet.zip -d /usr/local/share/nltk_data/corpora/ \
    && rm /tmp/wordnet.zip

# Download Open Multilingual WordNet
RUN curl -fL \
    https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/omw-1.4.zip \
    -o /tmp/omw-1.4.zip \
    && unzip -q /tmp/omw-1.4.zip -d /usr/local/share/nltk_data/corpora/ \
    && rm /tmp/omw-1.4.zip

# Verify WordNet installation
RUN python -c "import nltk; nltk.data.find('corpora/wordnet'); print('WordNet installed successfully')"

# Copy Django application
COPY todolist/ /app/

# Application port
EXPOSE 8000

# Start Django application
CMD ["sh", "-c", "python manage.py migrate && python manage.py collectstatic --noinput && daphne -b 0.0.0.0 -p ${PORT:-8000} todolist.asgi:application"]
