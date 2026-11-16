
# 1. Select the Python runtime
FROM python:3.12.11-slim

# 2. Prevent Python from writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# 3. Display Python logs immediately
ENV PYTHONUNBUFFERED=1

# 4. Set the working directory inside the container
WORKDIR /app

# 5. Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 6. Copy the Python requirements
COPY todolist/requirements.txt /app/requirements.txt

# 7. Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 8. Copy Django application source code
COPY todolist/ /app/

# 9. Create a directory for collected static files
RUN mkdir -p /app/staticfiles

# 10. Expose the application port
EXPOSE 8000

# 11. Start Django using the ASGI server
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "todolist.asgi:application"]
