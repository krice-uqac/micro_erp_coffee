from sqlalchemy import Column, String, Integer, Numeric
from .db import Base


class Item(Base):
    __tablename__ = "items"

    item_id = Column(String(5), primary_key=True)
    sku = Column(String(15), unique=True, nullable=False)
    item_name = Column(String(50), nullable=False)
    item_cat = Column(String(20), nullable=False)
    item_size = Column(String(10), nullable=False)
    item_price = Column(Numeric(10, 2), nullable=False)


class Ingredient(Base):
    __tablename__ = "ingredients"

    ing_id = Column(String(16), primary_key=True)
    ing_name = Column(String(50), nullable=False)
    ing_weight = Column(Integer, nullable=False)
    ing_meas = Column(String(10), nullable=False)
    ing_price = Column(Numeric(10, 2), nullable=False)


class Recipe(Base):
    __tablename__ = "recipe"

    row_id = Column(Integer, primary_key=True)
    recipe_id = Column(String(15), nullable=False)  # FK to items.sku
    ing_id = Column(String(16), nullable=False)
    quantity = Column(Integer, nullable=False)
