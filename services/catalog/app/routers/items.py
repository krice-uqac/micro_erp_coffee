from fastapi import APIRouter, HTTPException, status, Query#
from sqlalchemy import select

from app.db import get_session
from app.models import Item
from app.schemas import ItemRead, ItemsBatchRequest, ItemsBatchResponse

router = APIRouter()

@router.get("/", response_model=list[ItemRead])
def list_items(limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
    """Return all items."""
    with get_session() as session:
        stmt = select(Item).order_by(Item.item_id).limit(limit).offset(offset)
        rows = session.execute(stmt).scalars().all()
    return [ItemRead.model_validate(row) for row in rows]

@router.get("/{item_id}", response_model=ItemRead)
def get_item(item_id: str):
    with get_session() as session:
        item = session.execute(
            select(Item).where(Item.item_id == item_id)
        ).scalar_one_or_none()

        if item is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item {item_id} not found",
            )

        return ItemRead.model_validate(item)


@router.post("/batch", response_model=ItemsBatchResponse)
def get_items_batch(req: ItemsBatchRequest):
    if not req.item_ids:
        return ItemsBatchResponse(items=[])

    with get_session() as session:
        items = (
            session.execute(select(Item).where(Item.item_id.in_(req.item_ids)))
            .scalars()
            .all()
        )

        return ItemsBatchResponse(items=[ItemRead.model_validate(it) for it in items])
