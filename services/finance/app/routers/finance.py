from decimal import Decimal

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.db import get_session
from app.models import OrderCogs
from app.schemas import CogsIn, OrderCogsRead
from app.celery_app import celery_app

router = APIRouter()


@router.post("/cogs", status_code=202)
def record_cogs(body: CogsIn):
    """
    Accepts COGS data (usually called by inventory service) and enqueues
    a Celery task to persist it.
    """
    task = celery_app.send_task(
        "app.tasks.finance_tasks.store_cogs",
        args=[body.model_dump()],
    )
    return {"task_id": task.id, "order_id": body.order_id, "status": "QUEUED"}


@router.get("/cogs/{order_id}", response_model=OrderCogsRead)
def get_cogs(order_id: str):
    with get_session() as session:
        oc = session.execute(
            select(OrderCogs).where(OrderCogs.order_id == order_id)
        ).scalar_one_or_none()

        if not oc:
            raise HTTPException(status_code=404, detail="COGS not found")

        return OrderCogsRead(
            order_id=oc.order_id,
            total_cogs=Decimal(oc.total_cogs),
            currency=oc.currency,
        )
