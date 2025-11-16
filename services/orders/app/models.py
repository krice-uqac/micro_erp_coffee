from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Column,
    String,
    Integer,
    Numeric,
    DateTime,
)
from sqlalchemy.orm import relationship

from .db import Base


class Item(Base):
    __tablename__ = "items"
    # Schema: coffee.items

    item_id = Column(String(5), primary_key=True)
    sku = Column(String(15), unique=True, nullable=False)
    item_name = Column(String(50), nullable=False)
    item_cat = Column(String(20), nullable=False)
    item_size = Column(String(10), nullable=False)
    item_price = Column(Numeric(10, 2), nullable=False)

    # Backref from OrderLine: orders = relationship("Order", back_populates="item")


class Order(Base):
    __tablename__ = "orders"
    # Schema: coffee.orders

    row_id = Column(Integer, primary_key=True)  # SMALLINT IDENTITY in DB
    order_id = Column(String(32), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    item_id = Column(String(5), nullable=False)  # FK to items.item_id (enforced in DB)
    quantity = Column(Integer, nullable=False)
    cust_name = Column(String(50), nullable=False)
    in_or_out = Column(String(16))  # order_type_enum in DB: IN, OUT, DRIVE, etc.
    status = Column(String(32), nullable=False, default="PENDING")

    # optional relationship if you want: item = relationship("Item")
    
class Recipe(Base):
    __tablename__ = "recipe"
    # schema: coffee.recipe

    row_id = Column(Integer, primary_key=True)
    recipe_id = Column(String(15), nullable=False)  # FK to items.sku in DB
    ing_id = Column(String(16), nullable=False)
    quantity = Column(Integer, nullable=False)      # qty of ingredient per 1 item
