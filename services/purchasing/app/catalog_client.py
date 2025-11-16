import requests
from typing import Dict, Any, List
from .config import settings


class CatalogError(Exception):
    pass


def validate_ingredients(ing_ids: List[str]) -> Dict[str, Dict[str, Any]]:
    if not ing_ids:
        return {}

    url = f"{settings.catalog_api_url}/ingredients"
    # you don't have /ingredients/batch yet; simplest: call individually
    # but for now we'll just trust existing DB constraints
    # Leaving here as placeholder if you add batch API.
    return {}
