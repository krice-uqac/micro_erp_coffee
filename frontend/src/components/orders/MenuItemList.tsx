// src/components/orders/MenuItemList.tsx
import React from "react";
import type { CatalogItem } from "../../types/catalog";

interface Props {
  items: CatalogItem[];
  onAdd: (item: CatalogItem) => void;
}

const MenuItemList: React.FC<Props> = ({ items, onAdd }) => {
  return (
    <div className="space-y-2">
      {items.map((item) => (
        <button
          key={item.item_id}
          onClick={() => onAdd(item)}
          className="flex w-full flex-col rounded-lg border border-slate-200 bg-white px-4 py-3 text-left shadow-sm hover:border-slate-300"
        >
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm font-semibold text-slate-900">
                {item.item_name}
              </div>
              <div className="text-xs text-slate-500">
                {item.item_cat} • {item.item_size}
              </div>
            </div>
            <div className="text-sm font-mono text-slate-800">
              ${Number(item.item_price).toFixed(2)}
            </div>
          </div>
        </button>
      ))}
      {items.length === 0 && (
        <div className="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-3 text-sm text-slate-500">
          No items found.
        </div>
      )}
    </div>
  );
};

export default MenuItemList;
