// src/components/orders/OrderCart.tsx
import React from "react";
import type { CatalogItem } from "../../types/catalog";

export interface CartLine {
  item: CatalogItem;
  quantity: number;
}

interface Props {
  cart: CartLine[];
  onChangeQuantity: (itemId: string, quantity: number) => void;
  onRemove: (itemId: string) => void;
}

const OrderCart: React.FC<Props> = ({ cart, onChangeQuantity, onRemove }) => {
  const total = cart.reduce(
    (sum, line) => sum + Number(line.item.item_price) * line.quantity,
    0
  );

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <h3 className="mb-3 text-sm font-semibold text-slate-900">Order Cart</h3>
      <div className="space-y-2">
        {cart.map((line) => (
          <div
            key={line.item.item_id}
            className="flex items-center justify-between rounded-lg border border-slate-100 px-3 py-2"
          >
            <div className="flex flex-col">
              <span className="text-sm font-medium text-slate-900">
                {line.item.item_name}
              </span>
              <span className="text-xs text-slate-500">
                {line.item.item_cat} • {line.item.item_size}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <input
                type="number"
                min={1}
                className="w-16 rounded-md border border-slate-300 px-2 py-1 text-right text-xs"
                value={line.quantity}
                onChange={(e) =>
                  onChangeQuantity(
                    line.item.item_id,
                    Math.max(1, Number(e.target.value) || 1)
                  )
                }
              />
              <span className="w-16 text-right text-xs font-mono">
                ${(
                  Number(line.item.item_price) * line.quantity
                ).toFixed(2)}
              </span>
              <button
                onClick={() => onRemove(line.item.item_id)}
                className="text-xs text-rose-600 hover:text-rose-700"
              >
                ✕
              </button>
            </div>
          </div>
        ))}
        {cart.length === 0 && (
          <p className="text-sm text-slate-500">No items in cart.</p>
        )}
      </div>
      <div className="mt-3 flex items-center justify-between border-t border-slate-100 pt-3">
        <span className="text-xs font-semibold uppercase text-slate-500">
          Total
        </span>
        <span className="text-sm font-mono font-semibold text-slate-900">
          ${total.toFixed(2)}
        </span>
      </div>
    </div>
  );
};

export default OrderCart;
