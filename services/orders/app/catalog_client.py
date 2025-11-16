import requests
from typing import Dict, Any, List

from .config import settings


class CatalogError(Exception):
    pass


def get_items(item_ids: List[str]) -> Dict[str, Dict[str, Any]]:
    """
    Call Catalog /items/batch and return mapping item_id -> item JSON.
    """
    if not item_ids:
        return {}

    url = f"{settings.catalog_api_url}/items/batch"
    try:
        resp = requests.post(url, json={"item_ids": item_ids}, timeout=5)
    except requests.RequestException as exc:
        raise CatalogError(f"Error calling catalog service: {exc}") from exc

    if resp.status_code >= 400:
        raise CatalogError(
            f"Catalog items batch returned {resp.status_code}: {resp.text}"
        )

    data = resp.json()
    items = data.get("items", [])
    return {it["item_id"]: it for it in items}


def get_recipes_for_skus(skus: List[str]) -> List[Dict[str, Any]]:
    """
    Call Catalog /recipes/batch and return list of recipe rows:
    [{ "recipe_id": sku, "ing_id": ..., "quantity": ... }, ...]
    """
    if not skus:
        return []

    url = f"{settings.catalog_api_url}/recipes/batch"
    try:
        resp = requests.post(url, json={"skus": skus}, timeout=5)
    except requests.RequestException as exc:
        raise CatalogError(f"Error calling catalog service: {exc}") from exc

    if resp.status_code >= 400:
        raise CatalogError(
            f"Catalog recipes batch returned {resp.status_code}: {resp.text}"
        )

    data = resp.json()
    return data.get("recipes", [])
