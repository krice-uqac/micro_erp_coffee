from typing import Dict, Any, List

from sqlalchemy import select, update, func

from app.celery_app import celery_app
from app.db import get_session
from app.models import PurchaseOrder, PurchaseOrderLine
from app.inventory_client import receive_to_inventory, InventoryReceiveError


@celery_app.task(name="app.tasks.purchasing_tasks.create_purchase_order")
def create_purchase_order(payload: Dict[str, Any]):
    po_id: str = payload["po_id"]
    supplier_id: str = payload["supplier_id"]
    currency: str = payload["currency"]
    lines: List[Dict[str, Any]] = payload["lines"]

    if not lines:
        return

    with get_session() as session:
        exists = (
            session.execute(
                select(func.count()).select_from(PurchaseOrder).where(PurchaseOrder.po_id == po_id)
            )
            .scalar_one()
        )
        if exists:
            return  # idempotent / ignore duplicates

        po = PurchaseOrder(
            po_id=po_id,
            supplier_id=supplier_id,
            status="OPEN",
            currency=currency,
        )
        session.add(po)

        line_no = 1
        for l in lines:
            session.add(
                PurchaseOrderLine(
                    po_id=po_id,
                    line_no=line_no,
                    ing_id=l["ing_id"],
                    qty_ordered=int(l["qty_ordered"]),
                    unit_cost=l["unit_cost"],
                )
            )
            line_no += 1


@celery_app.task(name="app.tasks.purchasing_tasks.receive_purchase_order")
def receive_purchase_order(po_id: str):
    """
    Marks PO RECEIVED and calls Inventory service to actually receive stock.
    """
    from app.db import get_session  # local import

    with get_session() as session:
        po = session.execute(
            select(PurchaseOrder).where(PurchaseOrder.po_id == po_id)
        ).scalar_one_or_none()

        if not po:
            raise ValueError(f"PO {po_id} not found")

        if po.status == "RECEIVED":
            return

        lines = (
            session.execute(
                select(PurchaseOrderLine).where(PurchaseOrderLine.po_id == po_id)
            )
            .scalars()
            .all()
        )

    receipt_lines = [
        {
            "ing_id": l.ing_id,
            "quantity": l.qty_ordered,
            "unit_cost": float(l.unit_cost),
        }
        for l in lines
    ]

    # Call Inventory to apply receipt
    try:
        receive_to_inventory(po_id=po_id, lines=receipt_lines)
    except InventoryReceiveError as exc:
        raise exc

    # On success, set status RECEIVED
    with get_session() as session:
        session.execute(
            update(PurchaseOrder)
            .where(PurchaseOrder.po_id == po_id)
            .values(status="RECEIVED")
        )
