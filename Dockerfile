FROM python:3.12-slim

WORKDIR /app

# Copy requirements first (Docker layer caching)
COPY requirements.txt .

# Install deps (no cache = smaller image)
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY main.py .

# Cloud Run requirements
EXPOSE 8080
ENV PORT=8080
ENV PYTHONUNBUFFERED=1

# Production uvicorn command
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
