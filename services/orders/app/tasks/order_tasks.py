from typing import Dict, Any, List
from decimal import Decimal

from sqlalchemy import select, update, func

from app.celery_app import celery_app
from app.db import get_session
from app.models import Order
from app.cache import invalidate_order_cache
from app.inventory_client import reserve_inventory, InventoryReservationError
from app.catalog_client import get_items, get_recipes_for_skus, CatalogError


@celery_app.task(name="app.tasks.order_tasks.place_order")
def place_order(payload: Dict[str, Any]):
    """
    Payload:
    {
      "order_id": "ORD-...",
      "cust_name": "...",
      "in_or_out": "IN",
      "lines": [
        { "item_id": "CF001", "quantity": 2 },
        ...
      ]
    }

    Steps:
    1) Validate items via Catalog.
    2) Insert order rows (status=PENDING).
    3) Get recipes via Catalog (sku -> ingredients).
    4) Compute ingredient requirements and call Inventory to reserve.
    5) On success: status=CONFIRMED; on failure: status=OUT_OF_STOCK.
    """
    from app.db import get_session  # for Celery pickling

    order_id: str = payload["order_id"]
    cust_name: str = payload["cust_name"]
    in_or_out: str = payload["in_or_out"]
    lines: List[Dict[str, Any]] = payload["lines"]

    if not lines:
        return

    # 1) Validate items and get catalog metadata
    item_ids = sorted({line["item_id"] for line in lines})
    try:
        items_map = get_items(item_ids)
    except CatalogError as exc:
        # fail early; nothing persisted yet
        raise exc

    missing = set(item_ids) - set(items_map.keys())
    if missing:
        raise ValueError(f"Unknown item_id(s) in Catalog: {', '.join(sorted(missing))}")

    # 2) Insert order rows with status=PENDING
    with get_session() as session:
        for line in lines:
            session.add(
                Order(
                    order_id=order_id,
                    item_id=line["item_id"],
                    quantity=int(line["quantity"]),
                    cust_name=cust_name,
                    in_or_out=in_or_out,
                )
            )
        # commit via context manager

    # 3) Get recipes for the SKUs of the items
    skus = sorted({items_map[it_id]["sku"] for it_id in item_ids})
    try:
        recipe_rows = get_recipes_for_skus(skus)
    except CatalogError as exc:
        # If we can't get recipes, mark OUT_OF_STOCK (or some error)
        with get_session() as session:
            session.execute(
                update(Order)
                .where(Order.order_id == order_id)
                .values(status="OUT_OF_STOCK")
            )
        invalidate_order_cache(order_id)
        raise exc

    # Map sku -> list of its recipe rows
    recipes_by_sku: Dict[str, List[Dict[str, Any]]] = {}
    for r in recipe_rows:
        recipes_by_sku.setdefault(r["recipe_id"], []).append(r)

    # 4) Aggregate ingredients for the whole order
    ingredient_totals: Dict[str, int] = {}

    for line in lines:
        item_id = line["item_id"]
        qty_items = int(line["quantity"])
        sku = items_map[item_id]["sku"]

        rows_for_sku = recipes_by_sku.get(sku, [])
        # If no recipe: treat as requiring no ingredients
        for r in rows_for_sku:
            ing_id = r["ing_id"]
            per_item_qty = int(r["quantity"])
            total_for_line = qty_items * per_item_qty
            ingredient_totals[ing_id] = (
                ingredient_totals.get(ing_id, 0) + total_for_line
            )

    ingredient_lines = [
        {"ing_id": ing_id, "quantity": qty}
        for ing_id, qty in ingredient_totals.items()
        if qty > 0
    ]

    # If no ingredients, treat as auto-confirmed
    if not ingredient_lines:
        with get_session() as session:
            session.execute(
                update(Order)
                .where(Order.order_id == order_id)
                .values(status="CONFIRMED")
            )
        invalidate_order_cache(order_id)
        return

    # Call Inventory to reserve ingredients
    try:
        reserve_inventory(order_id=order_id, ingredient_lines=ingredient_lines)
    except InventoryReservationError as exc:
        with get_session() as session:
            session.execute(
                update(Order)
                .where(Order.order_id == order_id)
                .values(status="OUT_OF_STOCK")
            )
        invalidate_order_cache(order_id)
        raise exc
    else:
        with get_session() as session:
            session.execute(
                update(Order)
                .where(Order.order_id == order_id)
                .values(status="CONFIRMED")
            )
        invalidate_order_cache(order_id)
