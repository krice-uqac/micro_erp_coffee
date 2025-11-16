from typing import Dict, Any, List

from sqlalchemy import select, update

from app.celery_app import celery_app
from app.db import get_session
from app.models import Order, Item, Recipe
from app.cache import invalidate_order_cache
from app.inventory_client import reserve_inventory, InventoryReservationError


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

    This task:
    - Validates items exist.
    - Inserts one row per line into orders table.
    - (Optionally later) could call inventory service to reserve stock.
    """
    from app.db import get_session  # local import for Celery friendliness

    order_id: str = payload["order_id"]
    cust_name: str = payload["cust_name"]
    in_or_out: str = payload["in_or_out"]
    lines: List[Dict[str, Any]] = payload["lines"]

    if not lines:
        # nothing to do; could raise instead
        return

    with get_session() as session:
        # Simple validation: check all items exist
        item_ids = {line["item_id"] for line in lines}
        if item_ids:
            items_in_db = (
                session.execute(
                    select(Item.item_id).where(Item.item_id.in_(item_ids))
                )
                .scalars()
                .all()
            )
            missing = item_ids - set(items_in_db)
            if missing:
                # in a real system, you'd handle this more gracefully and persist failure
                raise ValueError(f"Unknown item_id(s): {', '.join(sorted(missing))}")

        # Insert one row per order line
        for line in lines:
            session.add(
                Order(
                    order_id=order_id,
                    item_id=line["item_id"],
                    quantity=int(line["quantity"]),
                    cust_name=cust_name,
                    in_or_out=in_or_out,
                    # created_at defaults to now()
                )
            )
        # commit via context manager

    # Invalidate cache (if any previous view of that order existed)
    invalidate_order_cache(order_id)
    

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
    1) Validate items exist.
    2) Insert one row per line in coffee.orders (status defaults to PENDING).
    3) Use recipe table to compute ingredient requirements.
    4) Call inventory service to reserve ingredients.
    5) On success -> mark order status CONFIRMED.
       On failure -> mark order status OUT_OF_STOCK and re-raise.
    """
    from app.db import get_session  # local import for Celery friendliness

    order_id: str = payload["order_id"]
    cust_name: str = payload["cust_name"]
    in_or_out: str = payload["in_or_out"]
    lines: List[Dict[str, Any]] = payload["lines"]

    if not lines:
        return

    # -------------------------------
    # 1 & 2: Validate and insert rows
    # -------------------------------
    with get_session() as session:
        item_ids = {line["item_id"] for line in lines}

        # Fetch items (to also get SKU for recipe lookup)
        items: List[Item] = (
            session.execute(
                select(Item).where(Item.item_id.in_(item_ids))
            )
            .scalars()
            .all()
        )
        found_item_ids = {it.item_id for it in items}
        missing = item_ids - found_item_ids
        if missing:
            raise ValueError(f"Unknown item_id(s): {', '.join(sorted(missing))}")

        # Map item_id -> sku
        sku_by_item: Dict[str, str] = {it.item_id: it.sku for it in items}

        # Insert order rows (status=PENDING default)
        for line in lines:
            session.add(
                Order(
                    order_id=order_id,
                    item_id=line["item_id"],
                    quantity=int(line["quantity"]),
                    cust_name=cust_name,
                    in_or_out=in_or_out,
                    # created_at default, status default=PENDING
                )
            )
        # commit via context manager

    # -------------------------------------
    # 3: Compute ingredients via recipe
    # -------------------------------------
    # Need a new session to read recipe
    with get_session() as session:
        skus = list({sku_by_item[it_id] for it_id in sku_by_item})

        recipes: List[Recipe] = (
            session.execute(
                select(Recipe).where(Recipe.recipe_id.in_(skus))
            )
            .scalars()
            .all()
        )

        # Map recipe_id (sku) -> list of its recipe rows
        recipe_rows_by_sku: Dict[str, List[Recipe]] = {}
        for r in recipes:
            recipe_rows_by_sku.setdefault(r.recipe_id, []).append(r)

        # Aggregate ingredient usage for the full order
        ingredient_totals: Dict[str, int] = {}

        for line in lines:
            item_id = line["item_id"]
            qty_items = int(line["quantity"])
            sku = sku_by_item[item_id]

            recipe_rows = recipe_rows_by_sku.get(sku, [])
            if not recipe_rows:
                # No recipe defined -> treat as no ingredient usage
                # or raise, depending on your business rule
                continue

            for r in recipe_rows:
                # r.quantity = ingredient units per one item
                ing_qty = qty_items * int(r.quantity)
                ingredient_totals[r.ing_id] = ingredient_totals.get(r.ing_id, 0) + ing_qty

    # Build ingredient lines for inventory
    ingredient_lines: List[Dict[str, Any]] = [
        {"ing_id": ing_id, "quantity": qty}
        for ing_id, qty in ingredient_totals.items()
        if qty > 0
    ]

    # If no ingredients, you may treat order as confirmed without reservation
    if not ingredient_lines:
        with get_session() as session:
            session.execute(
                update(Order)
                .where(Order.order_id == order_id)
                .values(status="CONFIRMED")
            )
        invalidate_order_cache(order_id)
        return

    # -------------------------------------
    # 4 & 5: Call inventory service + compensate
    # -------------------------------------
    try:
        reserve_inventory(order_id=order_id, ingredient_lines=ingredient_lines)
    except InventoryReservationError as exc:
        # Set order status to OUT_OF_STOCK on failure
        with get_session() as session:
            session.execute(
                update(Order)
                .where(Order.order_id == order_id)
                .values(status="OUT_OF_STOCK")
            )
        invalidate_order_cache(order_id)
        # Re-raise so Celery logs and/or retries depending on your config
        raise exc
    else:
        # Reservation OK -> mark order CONFIRMED
        with get_session() as session:
            session.execute(
                update(Order)
                .where(Order.order_id == order_id)
                .values(status="CONFIRMED")
            )
        invalidate_order_cache(order_id)

