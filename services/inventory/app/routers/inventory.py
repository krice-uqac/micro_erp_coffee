from fastapi import APIRouter, HTTPException, status, Query
from sqlalchemy import select, join

from app.db import get_session
from app.models import Inventory
from app.schemas import InventoryRead, ReceiveRequest, ReserveRequest
from app.cache import (
    get_inventory_from_cache,
    set_inventory_cache,
)
from app.celery_app import celery_app

router = APIRouter()

@router.get("/", response_model=list[InventoryRead])
def list_inventory(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """
    List inventory rows, paginated.

    Returns only inventory-specific fields:
      - inv_id
      - ing_id
      - quantity
      - avg_unit_cost

    If the UI needs ingredient details (name, meas, etc.),
    it should call the Catalog service using ing_id.
    """
    with get_session() as session:
        stmt = (
            select(Inventory)
            .order_by(Inventory.inv_id)
            .limit(limit)
            .offset(offset)
        )
        rows = session.execute(stmt).scalars().all()
    
    return [InventoryRead.model_validate(row) for row in rows]


@router.get("/{inv_id}", response_model=InventoryRead)
def get_inventory(inv_id: str):
    """
    Return a single inventory row by inv_id (e.g. INV001).
    Only returns inventory-specific data:
      - inv_id
      - ing_id
      - quantity
      - avg_unit_cost
    If UI needs ingredient details, it must call Catalog service
    separately using ing_id.
    """
    cached = get_inventory_from_cache(inv_id)
    if cached:
        return InventoryRead.model_validate(cached)

    with get_session() as session:
        inv = session.execute(
            select(Inventory).where(Inventory.inv_id == inv_id)
        ).scalar_one_or_none()

        if inv is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No inventory record for inv_id={inv_id}",
            )

        result = InventoryRead.model_validate(inv)

    set_inventory_cache(inv_id, result.model_dump())
    return result


@router.post("/receive", status_code=status.HTTP_202_ACCEPTED)
def receive_stock(payload: ReceiveRequest):
    """
    Enqueue a FIFO task to receive stock (update inventory + movements).
    """
    task = celery_app.send_task(
        "app.tasks.inventory_tasks.receive_stock",
        args=[payload.model_dump()],
    )
    return {"task_id": task.id, "status": "QUEUED"}


@router.post("/reserve", status_code=status.HTTP_202_ACCEPTED)
def reserve_stock(payload: ReserveRequest):
    """
    Enqueue a FIFO task to reserve stock for an order.
    Assumes ing_id corresponds to the ingredient to deduct.
    """
    task = celery_app.send_task(
        "app.tasks.inventory_tasks.reserve_stock",
        args=[payload.model_dump()],
    )
    return {"task_id": task.id, "status": "QUEUED"}
