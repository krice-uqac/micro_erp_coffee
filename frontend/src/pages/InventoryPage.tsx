// frontend/src/pages/InventoryPage.tsx
import AppLayout from "../components/layout/AppLayout";
import InventoryTable from "../components/inventory/InventoryTable";
import { useInventory } from "../hooks/useInventory";
import { LoadingSpinner } from "../components/common/LoadingSpinner";

export default function InventoryPage() {
  const { data, loading, error, refresh } = useInventory();

  return (
      <div className="flex h-full flex-col gap-4 p-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-semibold text-gray-800">
              Inventory
            </h1>
            <p className="text-sm text-gray-500">
              Raw inventory rows from the Inventory service
              (inv_id, ing_id, quantity, avg_unit_cost).
            </p>
          </div>
          <button
            onClick={refresh}
            className="rounded-md border border-gray-300 bg-white px-3 py-1.5 text-sm font-medium text-gray-700 shadow-sm hover:bg-gray-50"
          >
            Refresh
          </button>
        </div>

        {loading && (
          <div className="flex flex-1 items-center justify-center">
            <LoadingSpinner />
          </div>
        )}

        {!loading && error && (
          <div className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {!loading && !error && data && (
          <InventoryTable rows={data} />
        )}
      </div>
  );
}
