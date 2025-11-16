// frontend/src/components/inventory/InventoryTable.tsx
import type { InventoryRow } from "../../types/inventory";

interface InventoryTableProps {
  rows: InventoryRow[];
}

export default function InventoryTable({ rows }: InventoryTableProps) {
  if (!rows.length) {
    return (
      <div className="w-full rounded-lg border border-dashed border-gray-300 p-6 text-center text-sm text-gray-500">
        No inventory records found.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-gray-200 bg-white shadow-sm">
      <table className="min-w-full text-left text-sm">
        <thead className="bg-gray-50 text-xs uppercase tracking-wide text-gray-500">
          <tr>
            <th className="px-4 py-3">Inv ID</th>
            <th className="px-4 py-3">Ingredient ID</th>
            <th className="px-4 py-3 text-right">Quantity</th>
            <th className="px-4 py-3 text-right">Avg Unit Cost</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {rows.map((row) => (
            <tr key={row.inv_id} className="hover:bg-gray-50">
              <td className="px-4 py-2 font-mono text-xs text-gray-800">
                {row.inv_id}
              </td>
              <td className="px-4 py-2 font-mono text-xs text-gray-700">
                {row.ing_id}
              </td>
              <td className="px-4 py-2 text-right tabular-nums">
                {row.quantity}
              </td>
              <td className="px-4 py-2 text-right tabular-nums">
                {row.avg_unit_cost != null
                  ? row.avg_unit_cost.toFixed(2)
                  : "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
