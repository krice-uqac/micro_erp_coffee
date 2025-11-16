from decimal import Decimal
from typing import Dict, Any, List

from app.celery_app import celery_app
from app.db import get_session
from app.models import OrderCogs, OrderCogsLine


@celery_app.task(name="app.tasks.finance_tasks.store_cogs")
def store_cogs(payload: Dict[str, Any]):
    order_id: str = payload["order_id"]
    currency: str = payload.get("currency", "CAD")
    lines: List[Dict[str, Any]] = payload["lines"]

    total = Decimal("0")
    for l in lines:
        total += Decimal(str(l["ext_cost"]))

    with get_session() as session:
        # Persist header
        oc = OrderCogs(
            order_id=order_id,
            total_cogs=total,
            currency=currency,
        )
        session.add(oc)

        # Persist lines
        for l in lines:
            session.add(
                OrderCogsLine(
                    order_id=order_id,
                    ing_id=l["ing_id"],
                    quantity=int(l["quantity"]),
                    unit_cost=Decimal(str(l["unit_cost"])),
                    ext_cost=Decimal(str(l["ext_cost"])),
                )
            )
