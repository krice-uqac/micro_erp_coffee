from celery import Celery

from .config import settings


celery_app = Celery(
    "inventory",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.tasks.inventory_tasks",
        "app.tasks.purchase_tasks",
    ],
)

celery_app.conf.update(
    task_default_queue="inventory",
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)
