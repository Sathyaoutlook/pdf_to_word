FROM python:3.11-slim

# Install system dependencies (tesseract, poppler, build tools)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       tesseract-ocr \
       poppler-utils \
       build-essential \
       libmagic1 \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements and install
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy project
COPY . /app

ENV PYTHONUNBUFFERED=1

# Set default command; increase timeout and worker count to give conversions more time.
# Adjust worker count based on available CPU/memory on your host.
CMD ["gunicorn", "pdf2word.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "120"]
