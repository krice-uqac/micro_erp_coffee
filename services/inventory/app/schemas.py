from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, Field


class InventoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    inv_id: str
    ing_id: str
    quantity: int
    avg_unit_cost: Optional[Decimal] = None


class ReceiveLine(BaseModel):
    ing_id: str
    quantity: int = Field(..., gt=0)
    unit_cost: Decimal


class ReceiveRequest(BaseModel):
    po_id: str
    lines: List[ReceiveLine]


class ReserveLine(BaseModel):
    ing_id: str
    quantity: int = Field(..., gt=0)
    ref_type: str = "ORDER"
    ref_id: str


class ReserveRequest(BaseModel):
    order_id: str
    lines: List[ReserveLine]

