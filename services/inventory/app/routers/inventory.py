from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, join

from app.db import get_session
from app.models import Inventory, Ingredient
from app.schemas import InventoryRead, ReceiveRequest, ReserveRequest
from app.cache import (
    get_inventory_from_cache,
    set_inventory_cache,
)
from app.celery_app import celery_app

router = APIRouter()


@router.get("/{ing_id}", response_model=InventoryRead)
def get_inventory(ing_id: str):
    # Try cache first
    cached = get_inventory_from_cache(ing_id)
    if cached:
        return InventoryRead(**cached)

    # Fallback to DB
    from app.db import get_session  # local import to avoid circular in some tools
    
    with get_session() as session:
        stmt = (
            select(
                Inventory.inv_id,
                Inventory.ing_id,
                Inventory.quantity,
                Inventory.avg_unit_cost,
                Ingredient.ing_name,           # 👈 description
            )
            .select_from(
                join(Inventory, Ingredient, Inventory.ing_id == Ingredient.ing_id)
            )
            .where(Inventory.ing_id == ing_id)
        )

        row = session.execute(stmt).fetchone()

        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No inventory record for ing_id={ing_id}",
            )

        # Convert SQL row to dict
        result = InventoryRead(
            ing_id=row.ing_id,
            ing_name=row.ing_name,
            quantity=row.quantity,
            avg_unit_cost=row.avg_unit_cost,
        )

        # Cache result
        set_inventory_cache(ing_id, result.model_dump())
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

