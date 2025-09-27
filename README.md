# AI Woo Orchestrator (FastAPI + Celery + SQLAlchemy)

This project is a working skeleton implementing:
- FastAPI backend with endpoints: /orders/start, /orders/{id}/status, /webhook/woocommerce
- Celery async worker and beat (Redis broker)
- PostgreSQL via SQLAlchemy (Alembic migrations included)
- MinIO-compatible S3 storage helpers
- SendGrid transactional email helper (example)
- React admin frontend (minimal)

## Quick local run (development)

1. Copy `.env.example` to `.env` and edit values.
2. Start services:
   ```
   docker compose up --build
   ```
3. Apply alembic migrations (in separate terminal inside container or locally):
   ```
   alembic -c alembic.ini upgrade head
   ```
4. Visit `http://localhost:8000` for the API and build the frontend to serve separately.

## Notes
- The AI clients are placeholders to allow local testing. Replace with Hugging Face / diffusers / OpenAI calls.
- The React frontend is minimal and intended as a starting point.
- For production, secure secrets, use managed databases, and configure HTTPS.


## Open-source AI wiring (Hugging Face / diffusers)

- To use Hugging Face Inference API for text or images, set `HUGGINGFACE_API_TOKEN` (or `OPENAI_API_KEY`) in `.env`.
- Optionally set `TEXT_MODEL` and `IMAGE_MODEL` environment variables to choose models (e.g. `gpt2`, `EleutherAI/gpt-neo-2.7B`, `runwayml/stable-diffusion-v1-5`).
- Local text generation (transformers) or image generation (diffusers) will be attempted if the heavy ML libraries are installed. These require proper hardware (GPU) and model weights.

## WeasyPrint dependencies

- The provided multi-stage Dockerfile installs system libraries required by WeasyPrint (cairo, pango, gdk-pixbuf).
- On local machines, install these libs via your package manager (apt/yum/brew).

## GDPR cleanup

- A Celery Beat scheduled task `daily-gdpr-cleanup` is configured and will run `app.tasks.cleanup_old_jobs` daily at 03:00 UTC to remove old job records and delete associated S3 objects based on `RETENTION_DAYS`.
