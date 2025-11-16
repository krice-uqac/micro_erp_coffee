from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Column,
    String,
    Integer,
    Numeric,
    DateTime,
    ForeignKey,
    BigInteger,
)
from sqlalchemy.orm import relationship

from .db import Base


# ────────────────────────────────────────────────
# SUPPLIER
# ────────────────────────────────────────────────
class Supplier(Base):
    __tablename__ = "suppliers"

    supplier_id = Column(String(10), primary_key=True)
    sup_name = Column(String(100), nullable=False)
    contact_name = Column(String(100))
    contact_email = Column(String(120))
    phone = Column(String(40))


# ────────────────────────────────────────────────
# INGREDIENT
# ────────────────────────────────────────────────
class Ingredient(Base):
    __tablename__ = "ingredients"

    ing_id = Column(String(16), primary_key=True)
    ing_name = Column(String(50), nullable=False)
    ing_weight = Column(Integer, nullable=False)         # e.g. grams per bag
    ing_meas = Column(String(10), nullable=False)        # e.g. GRAM or ML
    ing_price = Column(Numeric(10, 2), nullable=False)   # default catalog cost


# ────────────────────────────────────────────────
# INVENTORY
# ────────────────────────────────────────────────
class Inventory(Base):
    __tablename__ = "inventory"

    inv_id = Column(String(16), primary_key=True)         # usually = ing_id
    ing_id = Column(String(16), ForeignKey("ingredients.ing_id", onupdate="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False)
    avg_unit_cost = Column(Numeric(12, 4))                # weighted average

    ingredient = relationship("Ingredient")


# ────────────────────────────────────────────────
# INVENTORY MOVEMENTS
# ────────────────────────────────────────────────
class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    move_id = Column(BigInteger, primary_key=True, autoincrement=True)
    ing_id = Column(String(16), ForeignKey("ingredients.ing_id"), nullable=False)
    move_type = Column(String(16))                         # e.g. RECEIPT, ISSUE, ADJUST
    quantity = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 4))
    ext_cost = Column(Numeric(14, 4))
    ref_type = Column(String(16))                           # e.g. PO, MANUAL, ORDER
    ref_id = Column(String(32))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    ingredient = relationship("Ingredient")


# ────────────────────────────────────────────────
# PURCHASE ORDER
# ────────────────────────────────────────────────
class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    po_id = Column(String(12), primary_key=True)
    supplier_id = Column(String(10), ForeignKey("suppliers.supplier_id", onupdate="CASCADE"), nullable=False)
    status = Column(String(16), nullable=False)             # OPEN, CLOSED, CANCELLED
    currency = Column(String(3), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    supplier = relationship("Supplier")
    lines = relationship("PurchaseOrderLine", back_populates="purchase_order")


# ────────────────────────────────────────────────
# PURCHASE ORDER LINES
# ────────────────────────────────────────────────
class PurchaseOrderLine(Base):
    __tablename__ = "purchase_order_lines"

    po_id = Column(String(12), ForeignKey("purchase_orders.po_id", ondelete="CASCADE"), primary_key=True)
    line_no = Column(Integer, primary_key=True)
    ing_id = Column(String(16), ForeignKey("ingredients.ing_id", onupdate="CASCADE"), nullable=False)
    qty_ordered = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 4), nullable=False)

    purchase_order = relationship("PurchaseOrder", back_populates="lines")
    ingredient = relationship("Ingredient")
