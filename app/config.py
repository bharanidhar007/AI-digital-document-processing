import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    secret_key: str = os.getenv("SECRET_KEY")
    celery_broker_url: str = os.getenv("CELERY_BROKER_URL")
    celery_result_backend: str = os.getenv("CELERY_RESULT_BACKEND")

    database_url: str = os.getenv("DATABASE_URL")

    s3_endpoint: str = os.getenv("S3_ENDPOINT")
    s3_access_key: str = os.getenv("S3_ACCESS_KEY")
    s3_secret_key: str = os.getenv("S3_SECRET_KEY")
    s3_bucket: str = os.getenv("S3_BUCKET")
    s3_region: str = os.getenv("S3_REGION")
    s3_use_ssl: bool = os.getenv("S3_USE_SSL", "false").lower() == "true"

    openai_api_key: str = os.getenv("OPENAI_API_KEY")
    image_api_key: str = os.getenv("IMAGE_API_KEY")

    woo_secret: str = os.getenv("WOO_SECRET")
    woo_base_url: str = os.getenv("WOO_BASE_URL")
    woo_consumer_key: str = os.getenv("WOO_CONSUMER_KEY")
    woo_consumer_secret: str = os.getenv("WOO_CONSUMER_SECRET")

    sendgrid_api_key: str = os.getenv("SENDGRID_API_KEY")

    retention_days: int = int(os.getenv("RETENTION_DAYS", "30"))

    admin_user: str = os.getenv("ADMIN_USER", "admin")
    admin_pass: str = os.getenv("ADMIN_PASS", "adminpass")

settings = Settings()
