from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, Field


# --------- Inventory ---------


class InventoryBase(BaseModel):
    ing_id: str = Field(..., description="Ingredient ID")


class InventoryRead(InventoryBase):
    model_config = ConfigDict(from_attributes=True)
    
    ing_id: str
    ing_name: str
    quantity: int
    avg_unit_cost: Optional[Decimal] = None


class InventoryList(InventoryBase):
    quantity: int
    avg_unit_cost: Optional[Decimal] = None


class ReceiveLine(BaseModel):
    ing_id: str
    quantity: int = Field(..., gt=0)
    unit_cost: Decimal = Field(..., ge=0)
    ref_type: Optional[str] = None
    ref_id: Optional[str] = None


class ReceiveRequest(BaseModel):
    lines: List[ReceiveLine]


# --------- Purchase Orders ---------


class PurchaseOrderLineIn(BaseModel):
    ing_id: str
    qty_ordered: int = Field(..., gt=0)
    unit_cost: Decimal = Field(..., ge=0)


class PurchaseOrderCreate(BaseModel):
    po_id: str
    supplier_id: str
    currency: str = "CAD"
    lines: List[PurchaseOrderLineIn]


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
    lines: List[PurchaseOrderLineRead]
    
## Reserve Inventory
class ReserveLine(BaseModel):
    ing_id: str
    quantity: int = Field(..., gt=0)
    ref_type: Optional[str] = None
    ref_id: Optional[str] = None
    
class ReserveRequest(BaseModel):
    order_id: str
    lines: List[ReserveLine]
