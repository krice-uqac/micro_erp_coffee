from decimal import Decimal
from typing import Dict, Any, List

from sqlalchemy import select

from app.celery_app import celery_app
from app.db import get_session
from app.models import Inventory, InventoryMovement
from app.cache import invalidate_inventory_cache
from app.finance_client import send_cogs, FinanceError


def _apply_issue(
    session,
    ing_id: str,
    quantity: int,
    ref_type: str | None = None,
    ref_id: str | None = None,
) -> Dict[str, Any]:
    """
    Decrease inventory and insert ISSUE movement.
    Returns a dict suitable for COGS calculation.
    """
    inv = session.execute(
        select(Inventory).where(Inventory.ing_id == ing_id).with_for_update()
    ).scalar_one_or_none()

    if inv is None:
        raise ValueError(f"No inventory row for ing_id={ing_id}")

    if inv.quantity is None:
        inv.quantity = 0

    if inv.quantity < quantity:
        raise ValueError(
            f"Insufficient stock for ing_id={ing_id}: have {inv.quantity}, need {quantity}"
        )

    inv.quantity -= quantity

    unit_cost = inv.avg_unit_cost if inv.avg_unit_cost is not None else Decimal("0")
    ext_cost = unit_cost * quantity

    movement = InventoryMovement(
        ing_id=ing_id,
        move_type="ISSUE",
        quantity=-quantity,
        unit_cost=unit_cost,
        ext_cost=-ext_cost,
        ref_type=ref_type or "ORDER",
        ref_id=ref_id,
    )
    session.add(movement)

    return {
        "ing_id": ing_id,
        "quantity": quantity,
        "unit_cost": unit_cost,
        "ext_cost": ext_cost,
    }


def _apply_receipt(
    session,
    ing_id: str,
    quantity: int,
    unit_cost: Decimal,
    ref_type: str | None = None,
    ref_id: str | None = None,
):
    """
    Core function to apply a stock receipt:
    - lock inventory row
    - update quantity and avg_unit_cost (weighted avg)
    - insert inventory movement
    """
    # Lock row for update (if exists)
    inv = session.execute(
        select(Inventory).where(Inventory.ing_id == ing_id).with_for_update()
    ).scalar_one_or_none()

    if inv is None:
        # one row per ingredient; use ing_id as inv_id
        inv = Inventory(
            inv_id=ing_id,
            ing_id=ing_id,
            quantity=0,
            avg_unit_cost=None,
        )
        session.add(inv)
        session.flush()

    old_qty = inv.quantity or 0
    old_avg = inv.avg_unit_cost if inv.avg_unit_cost is not None else Decimal("0")

    new_qty = old_qty + quantity
    if new_qty <= 0:
        # Avoid negative; business rule: never drop below zero
        new_qty = 0

    if old_qty == 0 or inv.avg_unit_cost is None:
        new_avg = unit_cost
    else:
        new_avg = (old_qty * old_avg + quantity * unit_cost) / Decimal(new_qty)

    inv.quantity = int(new_qty)
    inv.avg_unit_cost = new_avg

    movement = InventoryMovement(
        ing_id=ing_id,
        move_type="RECEIPT",
        quantity=quantity,
        unit_cost=unit_cost,
        ext_cost=unit_cost * quantity,
        ref_type=ref_type or "MANUAL",
        ref_id=ref_id,
    )
    session.add(movement)


@celery_app.task(name="app.tasks.inventory_tasks.receive_stock")
def receive_stock(payload: Dict[str, Any]):
    """
    Payload: { "lines": [ { ing_id, quantity, unit_cost, ref_type?, ref_id? }, ... ] }
    """
    lines: List[Dict[str, Any]] = payload["lines"]

    from app.db import get_session  # local import for Celery pickling friendliness

    with get_session() as session:
        affected_ing_ids: set[str] = set()

        for line in lines:
            ing_id = line["ing_id"]
            quantity = int(line["quantity"])
            unit_cost = Decimal(str(line["unit_cost"]))
            ref_type = line.get("ref_type")
            ref_id = line.get("ref_id")

            _apply_receipt(
                session=session,
                ing_id=ing_id,
                quantity=quantity,
                unit_cost=unit_cost,
                ref_type=ref_type,
                ref_id=ref_id,
            )

            affected_ing_ids.add(ing_id)

        # context manager commits here

    # Invalidate cache outside transaction
    for ing_id in affected_ing_ids:
        invalidate_inventory_cache(ing_id)


@celery_app.task(name="app.tasks.inventory_tasks.reserve_stock")
def reserve_stock(payload: Dict[str, Any]):
    """
    Payload:
    {
      "order_id": "...",
      "lines": [
        { "ing_id": "ING001", "quantity": 2, "ref_type": "ORDER", "ref_id": "ORD-..." },
        ...
      ]
    }
    """
    from app.db import get_session

    order_id = payload["order_id"]
    lines: List[Dict[str, Any]] = payload["lines"]

    affected_ing_ids: set[str] = set()
    cogs_lines: List[Dict[str, Any]] = []

    with get_session() as session:
        for line in lines:
            ing_id = line["ing_id"]
            quantity = int(line["quantity"])
            ref_type = line.get("ref_type") or "ORDER"
            ref_id = line.get("ref_id") or order_id

            cogs_line = _apply_issue(
                session=session,
                ing_id=ing_id,
                quantity=quantity,
                ref_type=ref_type,
                ref_id=ref_id,
            )
            affected_ing_ids.add(ing_id)
            cogs_lines.append(cogs_line)

        # commit via context manager

    for ing_id in affected_ing_ids:
        invalidate_inventory_cache(ing_id)

    # send COGS to Finance
    try:
        send_cogs(order_id=order_id, lines=cogs_lines, currency="CAD")
    except FinanceError as exc:
        # For now, we just let it raise so Celery logs it; you might later
        # make this non-fatal and add retries / dead-letter handling.
        raise exc
