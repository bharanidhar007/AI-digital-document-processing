from celery import Celery
from celery.schedules import crontab
from .config import settings

celery = Celery(
    "app",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery.conf.task_routes = {
    "app.tasks.generate_for_order": {"queue": "generation"},
    "app.tasks.cleanup_old_jobs": {"queue": "maintenance"},
}

# Schedule cleanup daily at 03:00 UTC
celery.conf.beat_schedule = {
    'daily-gdpr-cleanup': {
        'task': 'app.tasks.cleanup_old_jobs',
        'schedule': crontab(hour=3, minute=0),
        'args': (),
    },
}
