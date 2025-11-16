from datetime import datetime

from sqlalchemy import Column, String, Integer, Numeric, DateTime, BigInteger
from .db import Base


class OrderCogs(Base):
    __tablename__ = "order_cogs"

    row_id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_id = Column(String(32), nullable=False, index=True)
    total_cogs = Column(Numeric(14, 4), nullable=False)
    currency = Column(String(3), nullable=False, default="CAD")
    created_at = Column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )


class OrderCogsLine(Base):
    __tablename__ = "order_cogs_lines"

    row_id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_id = Column(String(32), nullable=False, index=True)
    ing_id = Column(String(16), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 4), nullable=False)
    ext_cost = Column(Numeric(14, 4), nullable=False)
