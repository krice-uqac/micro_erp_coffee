from app.celery_app import celery_app


@celery_app.task(name="app.tasks.catalog_tasks.noop")
def noop():
    return "ok"
