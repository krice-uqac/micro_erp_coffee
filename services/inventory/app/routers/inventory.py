from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, join

from app.db import get_session
from app.models import Inventory
from app.schemas import InventoryRead, ReceiveRequest, ReserveRequest
from app.cache import (
    get_inventory_from_cache,
    set_inventory_cache,
)
from app.celery_app import celery_app
from app.catalog_client import get_ingredient, CatalogError

router = APIRouter()


@router.get("/{ing_id}", response_model=InventoryRead)
def get_inventory(ing_id: str):
    # Cache first
    cached = get_inventory_from_cache(ing_id)
    if cached:
        return InventoryRead.model_validate(cached)

    with get_session() as session:
        inv = session.execute(
            select(Inventory).where(Inventory.ing_id == ing_id)
        ).scalar_one_or_none()

        if inv is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No inventory record for ing_id={ing_id}",
            )

        # Get ingredient metadata from Catalog
        try:
            ing_meta = get_ingredient(ing_id)
        except CatalogError:
            ing_name = ing_id  # fallback
        else:
            if not ing_meta:
                ing_name = ing_id
            else:
                ing_name = ing_meta["ing_name"]

        result = InventoryRead(
            ing_id=inv.ing_id,
            ing_name=ing_name,
            quantity=inv.quantity,
            avg_unit_cost=inv.avg_unit_cost,
        )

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
