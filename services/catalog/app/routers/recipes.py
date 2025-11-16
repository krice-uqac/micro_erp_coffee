from fastapi import APIRouter
from sqlalchemy import select

from app.db import get_session
from app.models import Recipe
from app.schemas import RecipeRowRead, RecipesBatchRequest, RecipesBatchResponse

router = APIRouter()


@router.post("/batch", response_model=RecipesBatchResponse)
def get_recipes_batch(req: RecipesBatchRequest):
    if not req.skus:
        return RecipesBatchResponse(recipes=[])

    with get_session() as session:
        rows = (
            session.execute(
                select(Recipe).where(Recipe.recipe_id.in_(req.skus))
            )
            .scalars()
            .all()
        )

        return RecipesBatchResponse(
            recipes=[RecipeRowRead.model_validate(r) for r in rows]
        )
