import requests
from typing import List, Dict, Any

from .config import settings


class InventoryReservationError(Exception):
    pass


def reserve_inventory(order_id: str, ingredient_lines: List[Dict[str, Any]]) -> None:
    """
    Call inventory service to reserve stock for an order.

    ingredient_lines: [{ "ing_id": str, "quantity": int }, ...]
    """
    url = f"{settings.inventory_api_url}/inventory/reserve"

    payload = {
        "order_id": order_id,
        "lines": [
            {
                "ing_id": line["ing_id"],
                "quantity": int(line["quantity"]),
                "ref_type": "ORDER",
                "ref_id": order_id,
            }
            for line in ingredient_lines
        ],
    }

    try:
        resp = requests.post(url, json=payload, timeout=5)
    except requests.RequestException as exc:
        raise InventoryReservationError(
            f"Error calling inventory service: {exc}"
        ) from exc

    if resp.status_code >= 400:
        raise InventoryReservationError(
            f"Inventory service returned {resp.status_code}: {resp.text}"
        )
