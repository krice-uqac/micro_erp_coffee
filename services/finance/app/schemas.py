from decimal import Decimal
from typing import List

from pydantic import BaseModel, Field


class CogsLineIn(BaseModel):
    ing_id: str
    quantity: int = Field(..., gt=0)
    unit_cost: Decimal
    ext_cost: Decimal


class CogsIn(BaseModel):
    order_id: str
    currency: str = "CAD"
    lines: List[CogsLineIn]


class OrderCogsRead(BaseModel):
    order_id: str
    total_cogs: Decimal
    currency: str
