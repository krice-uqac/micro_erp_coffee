from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class PurchaseOrderLineCreate(BaseModel):
    ing_id: str
    qty_ordered: int = Field(..., gt=0)
    unit_cost: Decimal = Field(..., ge=0)


class PurchaseOrderCreate(BaseModel):
    po_id: Optional[str] = None
    supplier_id: str
    currency: str = "CAD"
    lines: List[PurchaseOrderLineCreate]


class PurchaseOrderLineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    line_no: int
    ing_id: str
    qty_ordered: int
    unit_cost: Decimal


class PurchaseOrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    po_id: str
    supplier_id: str
    status: str
    currency: str
    created_at: str
    lines: List[PurchaseOrderLineRead]
