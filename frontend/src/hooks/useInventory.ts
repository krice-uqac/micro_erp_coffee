// frontend/src/hooks/useInventory.ts
import { useEffect, useState, useCallback } from "react";
import api from "../lib/apiClient";
import type { InventoryRow } from "../types/inventory";

interface UseInventoryState {
  data: InventoryRow[] | null;
  loading: boolean;
  error: string | null;
  refresh: () => void;
}

export function useInventory(limit: number = 100, offset: number = 0): UseInventoryState {
  const [data, setData] = useState<InventoryRow[] | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [reloadToken, setReloadToken] = useState(0);

  const refresh = useCallback(() => {
    setReloadToken((t) => t + 1);
  }, []);

  useEffect(() => {
    let cancelled = false;
    const fetchInventory = async () => {
      setLoading(true);
      setError(null);
      try {
        const res = await api.get<InventoryRow[]>("/inventory/", {
          params: { limit, offset },
        });
        if (!cancelled) {
          setData(res.data);
        }
      } catch (err: any) {
        if (!cancelled) {
          const msg =
            err?.response?.data?.detail ??
            err?.message ??
            "Failed to load inventory.";
          setError(msg);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    fetchInventory();
    return () => {
      cancelled = true;
    };
  }, [limit, offset, reloadToken]);

  return { data, loading, error, refresh };
}
