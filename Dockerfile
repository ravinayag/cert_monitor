FROM python:3.11-slim

# Install openssl (required for cert parsing)
RUN apt-get update && apt-get install -y openssl && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ /app/
COPY .env /app/.env

ENV CERT_PATH=/certs
ENV THRESHOLD_DAYS=45

CMD ["python", "/app/cert_check.py"]
