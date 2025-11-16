from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func
from uuid import uuid4
from decimal import Decimal

from app.db import get_session
from app.models import Order
from app.schemas import OrderCreate, OrderRead, OrderLineRead
from app.cache import get_order_from_cache, set_order_cache
from app.celery_app import celery_app
from app.catalog_client import get_items, CatalogError

router = APIRouter()


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
def create_order(payload: OrderCreate):
    order_id = payload.order_id or f"ORD-{uuid4().hex[:12].upper()}"
    data = payload.model_dump()
    data["order_id"] = order_id

    task = celery_app.send_task(
        "app.tasks.order_tasks.place_order",
        args=[data],
    )

    return {"task_id": task.id, "order_id": order_id, "status": "QUEUED"}


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: str):
    cached = get_order_from_cache(order_id)
    if cached:
        return OrderRead.model_validate(cached)

    with get_session() as session:
        header_stmt = (
            select(
                Order.order_id,
                Order.cust_name,
                Order.in_or_out,
                func.min(Order.created_at).label("created_at"),
                func.min(Order.status).label("status"),
            )
            .where(Order.order_id == order_id)
            .group_by(Order.order_id, Order.cust_name, Order.in_or_out)
        )

        header_row = session.execute(header_stmt).fetchone()
        if not header_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_id} not found",
            )

        lines_stmt = (
            select(
                Order.item_id,
                Order.quantity,
                Order.row_id,
            )
            .where(Order.order_id == order_id)
            .order_by(Order.row_id)
        )

        rows = session.execute(lines_stmt).fetchall()

    if not rows:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order {order_id} has no lines",
        )

    # Enrich via Catalog service
    item_ids = sorted({r.item_id for r in rows})
    try:
        items_map = get_items(item_ids)
    except CatalogError:
        items_map = {}

    lines: list[OrderLineRead] = []
    total = Decimal("0.00")

    for r in rows:
        meta = items_map.get(r.item_id)
        price = Decimal(str(meta["item_price"])) if meta else Decimal("0.00")
        line_total = price * r.quantity
        total += line_total

        lines.append(
            OrderLineRead(
                item_id=r.item_id,
                quantity=r.quantity,
                item_name=meta["item_name"] if meta else None,
                item_price=price,
                item_size=meta["item_size"] if meta else None,
                item_cat=meta["item_cat"] if meta else None,
            )
        )

    result = OrderRead(
        order_id=header_row.order_id,
        cust_name=header_row.cust_name,
        in_or_out=header_row.in_or_out,
        status=header_row.status,
        created_at=header_row.created_at.isoformat(),
        lines=lines,
        total_amount=total,
    )

    set_order_cache(order_id, result.model_dump())
    return result
