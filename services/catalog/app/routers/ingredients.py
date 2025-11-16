from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.db import get_session
from app.models import Ingredient
from app.schemas import IngredientRead

router = APIRouter()


@router.get("/{ing_id}", response_model=IngredientRead)
def get_ingredient(ing_id: str):
    with get_session() as session:
        ing = session.execute(
            select(Ingredient).where(Ingredient.ing_id == ing_id)
        ).scalar_one_or_none()

        if ing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingredient {ing_id} not found",
            )

        return IngredientRead.model_validate(ing)
