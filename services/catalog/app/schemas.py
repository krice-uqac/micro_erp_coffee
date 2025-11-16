from decimal import Decimal
from typing import List

from pydantic import BaseModel, ConfigDict


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    item_id: str
    sku: str
    item_name: str
    item_cat: str
    item_size: str
    item_price: Decimal


class IngredientRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ing_id: str
    ing_name: str
    ing_weight: int
    ing_meas: str
    ing_price: Decimal


class RecipeRowRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    recipe_id: str   # sku
    ing_id: str
    quantity: int


class ItemsBatchRequest(BaseModel):
    item_ids: List[str]


class ItemsBatchResponse(BaseModel):
    items: List[ItemRead]


class RecipesBatchRequest(BaseModel):
    skus: List[str]


class RecipesBatchResponse(BaseModel):
    recipes: List[RecipeRowRead]
