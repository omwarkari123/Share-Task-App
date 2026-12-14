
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
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 6. Copy the Python requirements
COPY todolist/requirements.txt /app/requirements.txt

# 7. Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 8. Copy Django application source code
COPY todolist/ /app/

# 9. Collect static files for WhiteNoise
RUN python manage.py collectstatic --noinput

# 10. Expose the application port
EXPOSE 8000

# 11. Start Django using the ASGI server
CMD ["sh", "-c", "daphne -b 0.0.0.0 -p ${PORT:-8000} todolist.asgi:application"]
