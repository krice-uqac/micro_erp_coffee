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
# INVENTORY
# ────────────────────────────────────────────────
class Inventory(Base):
    __tablename__ = "inventory"

    inv_id = Column(String(16), primary_key=True)  # usually = ing_id
    ing_id = Column(
        String(16), ForeignKey("ingredients.ing_id", onupdate="CASCADE"), nullable=False
    )
    quantity = Column(Integer, nullable=False)
    avg_unit_cost = Column(Numeric(12, 4))  # weighted average

    ingredient = relationship("Ingredient")


# ────────────────────────────────────────────────
# INVENTORY MOVEMENTS
# ────────────────────────────────────────────────
class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    move_id = Column(BigInteger, primary_key=True, autoincrement=True)
    ing_id = Column(String(16), ForeignKey("ingredients.ing_id"), nullable=False)
    move_type = Column(String(16))  # e.g. RECEIPT, ISSUE, ADJUST
    quantity = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 4))
    ext_cost = Column(Numeric(14, 4))
    ref_type = Column(String(16))  # e.g. PO, MANUAL, ORDER
    ref_id = Column(String(32))
    created_at = Column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )

    ingredient = relationship("Ingredient")
