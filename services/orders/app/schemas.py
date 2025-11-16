from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class OrderLineIn(BaseModel):
    item_id: str
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    """
    Command payload to create a full customer order with multiple items.
    """

    order_id: Optional[str] = None  # can be client-provided or generated
    cust_name: str
    in_or_out: str = "IN"  # must be valid order_type_enum value in DB
    lines: List[OrderLineIn]


class OrderLineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    item_id: str
    quantity: int
    item_name: Optional[str] = None
    item_price: Optional[Decimal] = None
    item_size: Optional[str] = None
    item_cat: Optional[str] = None


class OrderRead(BaseModel):
    """
    Aggregated order view (one order_id with multiple lines).
    """

    order_id: str
    cust_name: str
    in_or_out: str
    status: str
    created_at: str
    lines: List[OrderLineRead]
    total_amount: Decimal
