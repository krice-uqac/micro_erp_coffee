// src/pages/OrdersPage.tsx
import React, { useState } from "react";
import { useItems } from "../hooks/useItems";
import { useOrderStatus } from "../hooks/useOrderStatus";
import MenuItemList from "../components/orders/MenuItemList";
import OrderCart from "../components/orders/OrderCart";
import type { CartLine } from "../components/orders/OrderCart";
import { LoadingSpinner } from "../components/common/LoadingSpinner";
import api from "../lib/apiClient";
import type { CatalogItem } from "../types/catalog";
import type { OrderCreateResponse } from "../types/orders";

const OrdersPage: React.FC = () => {
  const { items, loading, error, refresh } = useItems();
  const [cart, setCart] = useState<CartLine[]>([]);
  const [customerName, setCustomerName] = useState("Walk-in");
  const [inOrOut, setInOrOut] = useState<"IN" | "OUT">("IN");
  const [submitting, setSubmitting] = useState(false);
  const [orderId, setOrderId] = useState<string | null>(null);
  const { order, loading: statusLoading } = useOrderStatus(orderId);

  const handleAddItem = (item: CatalogItem) => {
    setCart((prev) => {
      const existing = prev.find((x) => x.item.item_id === item.item_id);
      if (existing) {
        return prev.map((line) =>
          line.item.item_id === item.item_id
            ? { ...line, quantity: line.quantity + 1 }
            : line
        );
      }
      return [...prev, { item, quantity: 1 }];
    });
  };

  const handleChangeQuantity = (itemId: string, quantity: number) => {
    setCart((prev) =>
      prev.map((line) =>
        line.item.item_id === itemId ? { ...line, quantity } : line
      )
    );
  };

  const handleRemove = (itemId: string) => {
    setCart((prev) => prev.filter((line) => line.item.item_id !== itemId));
  };

  const handleSubmitOrder = async () => {
    if (!cart.length) return;
    setSubmitting(true);
    try {
      const payload = {
        cust_name: customerName.trim() || "Walk-in",
        in_or_out: inOrOut,
        lines: cart.map((line) => ({
          item_id: line.item.item_id,
          quantity: line.quantity,
        })),
      };

      const res = await api.post<OrderCreateResponse>("/orders", payload);
      setOrderId(res.data.order_id);
    } catch (err) {
      console.error("Failed to submit order", err);
    } finally {
      setSubmitting(false);
    }
  };

  const statusColor =
    order?.status === "CONFIRMED"
      ? "text-emerald-700 bg-emerald-50 border-emerald-200"
      : order?.status === "OUT_OF_STOCK"
      ? "text-rose-700 bg-rose-50 border-rose-200"
      : "text-slate-700 bg-slate-50 border-slate-200";

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold tracking-tight">Orders</h2>
        <button
          onClick={refresh}
          className="inline-flex items-center rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800"
        >
          Refresh menu
        </button>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-3">
          <h3 className="text-sm font-semibold text-slate-900">Menu</h3>
          {loading && <LoadingSpinner />}
          {error && (
            <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-2 text-sm text-rose-700">
              {error}
            </div>
          )}
          {items && !loading && (
            <MenuItemList items={items} onAdd={handleAddItem} />
          )}
        </div>

        <div className="space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <h3 className="mb-3 text-sm font-semibold text-slate-900">
              Customer
            </h3>
            <div className="space-y-2">
              <label className="block text-xs font-medium text-slate-600">
                Name
              </label>
              <input
                type="text"
                value={customerName}
                onChange={(e) => setCustomerName(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
              />

              <label className="block text-xs font-medium text-slate-600">
                In / Out
              </label>
              <div className="inline-flex rounded-lg border border-slate-300 bg-slate-50 p-0.5 text-xs">
                <button
                  type="button"
                  onClick={() => setInOrOut("IN")}
                  className={`rounded-md px-3 py-1 ${
                    inOrOut === "IN"
                      ? "bg-white text-slate-900 shadow-sm"
                      : "text-slate-500"
                  }`}
                >
                  In
                </button>
                <button
                  type="button"
                  onClick={() => setInOrOut("OUT")}
                  className={`rounded-md px-3 py-1 ${
                    inOrOut === "OUT"
                      ? "bg-white text-slate-900 shadow-sm"
                      : "text-slate-500"
                  }`}
                >
                  Out
                </button>
              </div>
            </div>
          </div>

          <OrderCart
            cart={cart}
            onChangeQuantity={handleChangeQuantity}
            onRemove={handleRemove}
          />

          <button
            type="button"
            disabled={!cart.length || submitting}
            onClick={handleSubmitOrder}
            className="flex w-full items-center justify-center rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-emerald-300"
          >
            {submitting ? "Submitting..." : "Place order"}
          </button>

          {orderId && (
            <div
              className={`mt-2 rounded-lg border px-3 py-2 text-xs ${statusColor}`}
            >
              <div className="flex items-center justify-between">
                <span className="font-semibold">Order ID:</span>
                <span className="font-mono">{orderId}</span>
              </div>
              <div className="mt-1 flex items-center justify-between">
                <span>Status:</span>
                <span className="font-semibold">
                  {statusLoading ? "Loading..." : order?.status ?? "PENDING"}
                </span>
              </div>
              {order?.total_amount != null && (
                <div className="mt-1 flex items-center justify-between">
                  <span>Total amount:</span>
                  <span className="font-mono">
                    ${order.total_amount.toFixed(2)}
                  </span>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default OrdersPage;
