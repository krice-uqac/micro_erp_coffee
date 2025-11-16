from datetime import datetime

from sqlalchemy import Column, String, Integer, Numeric, DateTime
from .db import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    supplier_id = Column(String(10), primary_key=True)
    sup_name = Column(String(100), nullable=False)
    contact_name = Column(String(100))
    contact_email = Column(String(120))
    phone = Column(String(40))


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    po_id = Column(String(12), primary_key=True)
    supplier_id = Column(String(10), nullable=False)
    status = Column(String(16), nullable=False)  # OPEN, RECEIVED, CANCELLED
    currency = Column(String(3), nullable=False)
    created_at = Column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )


class PurchaseOrderLine(Base):
    __tablename__ = "purchase_order_lines"

    po_id = Column(String(12), primary_key=True)
    line_no = Column(Integer, primary_key=True)
    ing_id = Column(String(16), nullable=False)
    qty_ordered = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 4), nullable=False)
