
FROM node:22-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install Python, Tesseract OCR and required system libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-venv \
    tesseract-ocr \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy backend, ML service and startup script
COPY backend ./backend
COPY ml-service ./ml-service
COPY start.sh ./start.sh

# Install Node.js dependencies
WORKDIR /app/backend
RUN npm ci

# Create Python virtual environment and install ML dependencies
WORKDIR /app/ml-service
RUN python3 -m venv /opt/venv
RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Return to application root
WORKDIR /app

RUN chmod +x /app/start.sh

EXPOSE 10000

CMD ["/app/start.sh"]
