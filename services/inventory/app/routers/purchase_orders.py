from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.db import get_session
from app.models import PurchaseOrder, PurchaseOrderLine
from app.schemas import (
    PurchaseOrderCreate,
    PurchaseOrderRead,
)
from app.celery_app import celery_app

router = APIRouter()


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
def create_purchase_order(payload: PurchaseOrderCreate):
    """
    Enqueue a FIFO task to create a purchase order with lines.
    """
    task = celery_app.send_task(
        "app.tasks.purchase_tasks.create_purchase_order",
        args=[payload.model_dump()],
    )
    return {"task_id": task.id, "status": "QUEUED"}


@router.post("/{po_id}/receive", status_code=status.HTTP_202_ACCEPTED)
def receive_purchase_order(po_id: str):
    """
    Enqueue a FIFO task to receive a purchase order.
    For simplicity, we assume full receipt of all lines.
    """
    task = celery_app.send_task(
        "app.tasks.purchase_tasks.receive_purchase_order",
        args=[{"po_id": po_id}],
    )
    return {"task_id": task.id, "status": "QUEUED"}


@router.get("/{po_id}", response_model=PurchaseOrderRead)
def get_purchase_order(po_id: str):
    with get_session() as session:
        po = session.execute(
            select(PurchaseOrder).where(PurchaseOrder.po_id == po_id)
        ).scalar_one_or_none()

        if po is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Purchase order {po_id} not found",
            )

        # Ensure lines are loaded
        po.lines  # access relationship

        return PurchaseOrderRead.model_validate(po)
