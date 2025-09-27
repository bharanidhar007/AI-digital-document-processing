# Multi-stage Dockerfile for backend with WeasyPrint system libraries and Python dependencies
FROM python:3.11-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Install system deps required for WeasyPrint (cairo, pango, gdk-pixbuf) and build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    curl \
    ca-certificates \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    libssl-dev \
    shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

FROM base AS builder
COPY requirements.txt .
# Install pip deps (including heavy ML libs if you choose)
RUN pip install --upgrade pip && pip wheel --wheel-dir=/wheels -r requirements.txt

FROM base AS final
COPY --from=builder /wheels /wheels
RUN pip install --no-index --find-links=/wheels -r /wheels/requirements.txt || pip install --no-cache-dir -r requirements.txt
COPY . /app
ENV PYTHONPATH=/app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
