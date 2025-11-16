import requests
from typing import List, Dict, Any

from .config import settings


class InventoryReceiveError(Exception):
    pass


def receive_to_inventory(po_id: str, lines: List[Dict[str, Any]]) -> None:
    """
    Call Inventory /inventory/receive with receipt lines derived from PO.
    lines: [{ing_id, quantity, unit_cost}, ...]
    """
    url = f"{settings.inventory_api_url}/inventory/receive"

    payload = {
        "po_id": po_id,
        "lines": [
            {
                "ing_id": l["ing_id"],
                "quantity": int(l["quantity"]),
                "unit_cost": str(l["unit_cost"]),
                "ref_type": "PO",
                "ref_id": po_id,
            }
            for l in lines
        ],
    }

    try:
        resp = requests.post(url, json=payload, timeout=5)
    except requests.RequestException as exc:
        raise InventoryReceiveError(f"Error calling inventory service: {exc}") from exc

    if resp.status_code >= 400:
        raise InventoryReceiveError(
            f"Inventory service returned {resp.status_code}: {resp.text}"
        )
