// src/hooks/useItems.ts
import { useEffect, useState } from "react";
import api from "../lib/apiClient";
import type { CatalogItem } from "../types/catalog";

interface UseItemsResult {
  items: CatalogItem[] | null;
  loading: boolean;
  error: string | null;
  refresh: () => void;
}

export function useItems(): UseItemsResult {
  const [items, setItems] = useState<CatalogItem[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setLoading(true);
      setError(null);
      try {
        // assumes GET /api/items returns an array of catalog items
        const res = await api.get<CatalogItem[]>("/items/");
        if (!cancelled) setItems(res.data);
      } catch (err: any) {
        if (!cancelled) {
          setError(err?.message ?? "Failed to load menu items");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();

    return () => {
      cancelled = true;
    };
  }, [reloadKey]);

  return {
    items,
    loading,
    error,
    refresh: () => setReloadKey((k) => k + 1),
  };
}
