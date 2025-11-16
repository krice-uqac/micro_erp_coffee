import requests
from typing import List, Dict, Any

from .config import settings


class FinanceError(Exception):
    pass


def send_cogs(order_id: str, lines: List[Dict[str, Any]], currency: str = "CAD") -> None:
    url = f"{settings.finance_api_url}/finance/cogs"
    payload = {
        "order_id": order_id,
        "currency": currency,
        "lines": [
            {
                "ing_id": l["ing_id"],
                "quantity": int(l["quantity"]),
                "unit_cost": str(l["unit_cost"]),
                "ext_cost": str(l["ext_cost"]),
            }
            for l in lines
        ],
    }

    try:
        resp = requests.post(url, json=payload, timeout=5)
    except requests.RequestException as exc:
        raise FinanceError(f"Error calling finance service: {exc}") from exc

    if resp.status_code >= 400:
        raise FinanceError(
            f"Finance service returned {resp.status_code}: {resp.text}"
        )
