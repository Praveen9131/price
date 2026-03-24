# Use a small official Python image as the base.
FROM python:3.12-slim

# Set Python and app runtime environment variables.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_HOST=0.0.0.0 \
    APP_PORT=7568

# Set the working directory inside the container.
WORKDIR /app

# Copy dependency list first (helps Docker layer caching).
COPY requirements.txt /app/requirements.txt

# Install Python dependencies.
RUN python -m pip install --upgrade pip \
    && python -m pip install --no-cache-dir -r /app/requirements.txt

# Copy the full application code into the container.
COPY . /app

# Document that the container listens on port 7568.
EXPOSE 7568

# Start FastAPI using uvicorn with env-based host and port.
CMD ["sh", "-c", "uvicorn main:app --host ${APP_HOST} --port ${APP_PORT}"]
