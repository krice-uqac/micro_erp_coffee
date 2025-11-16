from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.db import get_session
from app.models import Item
from app.schemas import ItemRead, ItemsBatchRequest, ItemsBatchResponse

router = APIRouter()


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
            session.execute(
                select(Item).where(Item.item_id.in_(req.item_ids))
            )
            .scalars()
            .all()
        )

        return ItemsBatchResponse(items=[ItemRead.model_validate(it) for it in items])
