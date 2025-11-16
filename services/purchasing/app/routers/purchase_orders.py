from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.db import get_session
from app.models import PurchaseOrder, PurchaseOrderLine
from app.schemas import PurchaseOrderCreate, PurchaseOrderRead, PurchaseOrderLineRead
from app.celery_app import celery_app

router = APIRouter()


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
def create_po(payload: PurchaseOrderCreate):
    po_id = payload.po_id or payload.supplier_id + "-PO"

    # enqueue creation to be FIFO / transactional
    task = celery_app.send_task(
        "app.tasks.purchasing_tasks.create_purchase_order",
        args=[{**payload.model_dump(), "po_id": po_id}],
    )

    return {"task_id": task.id, "po_id": po_id, "status": "QUEUED"}


@router.post("/{po_id}/receive", status_code=status.HTTP_202_ACCEPTED)
def receive_po(po_id: str):
    task = celery_app.send_task(
        "app.tasks.purchasing_tasks.receive_purchase_order",
        args=[po_id],
    )
    return {"task_id": task.id, "po_id": po_id, "status": "QUEUED"}


@router.get("/{po_id}", response_model=PurchaseOrderRead)
def get_po(po_id: str):
    with get_session() as session:
        po = session.execute(
            select(PurchaseOrder).where(PurchaseOrder.po_id == po_id)
        ).scalar_one_or_none()

        if not po:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"PO {po_id} not found",
            )

        lines = (
            session.execute(
                select(PurchaseOrderLine).where(PurchaseOrderLine.po_id == po_id)
            )
            .scalars()
            .all()
        )

    return PurchaseOrderRead(
        po_id=po.po_id,
        supplier_id=po.supplier_id,
        status=po.status,
        currency=po.currency,
        created_at=po.created_at.isoformat(),
        lines=[
            PurchaseOrderLineRead(
                line_no=l.line_no,
                ing_id=l.ing_id,
                qty_ordered=l.qty_ordered,
                unit_cost=l.unit_cost,
            )
            for l in lines
        ],
    )
