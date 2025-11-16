from celery import Celery
from .config import settings

celery_app = Celery(
    "purchasing",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.purchasing_tasks"],
)

celery_app.conf.update(
    task_default_queue="purchasing",
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)
