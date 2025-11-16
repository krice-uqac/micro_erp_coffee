from decimal import Decimal
from typing import Dict, Any, List

from sqlalchemy import select

from app.celery_app import celery_app
from app.db import get_session
from app.models import PurchaseOrder, PurchaseOrderLine
from app.tasks.inventory_tasks import _apply_receipt
from app.cache import invalidate_inventory_cache


@celery_app.task(name="app.tasks.purchase_tasks.create_purchase_order")
def create_purchase_order(payload: Dict[str, Any]):
    """
    Payload:
    {
      "po_id": "PO0001",
      "supplier_id": "SUP01",
      "currency": "CAD",
      "lines": [
        { "ing_id": "ING001", "qty_ordered": 100, "unit_cost": 2.5 },
        ...
      ]
    }
    """
    from app.db import get_session

    po_id: str = payload["po_id"]
    supplier_id: str = payload["supplier_id"]
    currency: str = payload.get("currency", "CAD")
    lines: List[Dict[str, Any]] = payload["lines"]

    with get_session() as session:
        existing = session.get(PurchaseOrder, po_id)
        if existing:
            # idempotent-ish: do nothing if already created
            return

        po = PurchaseOrder(
            po_id=po_id,
            supplier_id=supplier_id,
            status="OPEN",
            currency=currency,
        )
        session.add(po)
        session.flush()

        line_no = 1
        for line in lines:
            pol = PurchaseOrderLine(
                po_id=po_id,
                line_no=line_no,
                ing_id=line["ing_id"],
                qty_ordered=int(line["qty_ordered"]),
                unit_cost=Decimal(str(line["unit_cost"])),
            )
            session.add(pol)
            line_no += 1

        # commit via context manager


@celery_app.task(name="app.tasks.purchase_tasks.receive_purchase_order")
def receive_purchase_order(payload: Dict[str, Any]):
    """
    Payload:
      { "po_id": "PO0001" }
    For now, receive full quantity of all lines with their recorded unit_cost.
    """
    from app.db import get_session

    po_id: str = payload["po_id"]

    with get_session() as session:
        po = session.execute(
            select(PurchaseOrder).where(PurchaseOrder.po_id == po_id).with_for_update()
        ).scalar_one_or_none()

        if po is None:
            # nothing to do
            return

        # Load lines
        po.lines

        affected_ing_ids: set[str] = set()

        for line in po.lines:
            quantity = int(line.qty_ordered)
            unit_cost = Decimal(str(line.unit_cost))

            _apply_receipt(
                session=session,
                ing_id=line.ing_id,
                quantity=quantity,
                unit_cost=unit_cost,
                ref_type="PO",
                ref_id=po.po_id,
            )
            affected_ing_ids.add(line.ing_id)

        # Mark PO as CLOSED
        po.status = "CLOSED"

        # commit via context manager

    # Invalidate cache for each ingredient
    for ing_id in affected_ing_ids:
        invalidate_inventory_cache(ing_id)
