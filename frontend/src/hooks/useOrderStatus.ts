// src/hooks/useOrderStatus.ts
import { useEffect, useState } from "react";
import api from "../lib/apiClient";
import type { OrderDetail, OrderStatus } from "../types/orders";

interface UseOrderStatusResult {
  order: OrderDetail | null;
  loading: boolean;
  error: string | null;
}

const TERMINAL_STATUSES: OrderStatus[] = ["CONFIRMED", "OUT_OF_STOCK", "CANCELLED"];

export function useOrderStatus(orderId: string | null): UseOrderStatusResult {
  const [order, setOrder] = useState<OrderDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!orderId) return;

    let cancelled = false;
    let timeoutId: number | undefined;

    async function poll() {
      if (!orderId) return;
      setLoading(true);
      try {
        const res = await api.get<OrderDetail>(`/orders/${encodeURIComponent(orderId)}`);
        if (cancelled) return;

        setOrder(res.data);
        if (!TERMINAL_STATUSES.includes(res.data.status)) {
          // continue polling
          timeoutId = window.setTimeout(poll, 1000);
        }
      } catch (err: any) {
        if (!cancelled) {
          setError(err?.message ?? "Failed to load order status");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    poll();

    return () => {
      cancelled = true;
      if (timeoutId) window.clearTimeout(timeoutId);
    };
  }, [orderId]);

  return { order, loading, error };
}
