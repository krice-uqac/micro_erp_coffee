import requests
from typing import Optional, Dict, Any

from .config import settings


class CatalogError(Exception):
    pass


def get_ingredient(ing_id: str) -> Optional[Dict[str, Any]]:
    url = f"{settings.catalog_api_url}/ingredients/{ing_id}"
    try:
        resp = requests.get(url, timeout=3)
    except requests.RequestException as exc:
        raise CatalogError(f"Error calling catalog service: {exc}") from exc

    if resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        raise CatalogError(
            f"Catalog service returned {resp.status_code}: {resp.text}"
        )

    return resp.json()
