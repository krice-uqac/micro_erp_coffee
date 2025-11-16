// src/pages/PurchasingPage.tsx
import React, { useState } from "react";
import api from "../lib/apiClient";
import type {
  PurchaseOrderCreateInput,
  PurchaseOrderTaskResponse,
  PurchaseOrderLineInput,
} from "../types/purchasing";

const PurchasingPage: React.FC = () => {
  const [poId, setPoId] = useState("PO-1001");
  const [supplierId, setSupplierId] = useState("SUP001");
  const [currency, setCurrency] = useState("CAD");
  const [lines, setLines] = useState<PurchaseOrderLineInput[]>([
    { ing_id: "ING001", qty_ordered: 1000, unit_cost: 0.055 },
  ]);

  const [creating, setCreating] = useState(false);
  const [receiving, setReceiving] = useState(false);
  const [lastTask, setLastTask] = useState<PurchaseOrderTaskResponse | null>(
    null
  );
  const [receivePoId, setReceivePoId] = useState("PO-1001");

  const handleLineChange = (
    index: number,
    field: keyof PurchaseOrderLineInput,
    value: string
  ) => {
    setLines((prev) =>
      prev.map((l, i) =>
        i === index
          ? {
              ...l,
              [field]:
                field === "qty_ordered" || field === "unit_cost"
                  ? Number(value) || 0
                  : value,
            }
          : l
      )
    );
  };

  const handleAddLine = () => {
    setLines((prev) => [
      ...prev,
      { ing_id: "ING001", qty_ordered: 1, unit_cost: 0.0 },
    ]);
  };

  const handleRemoveLine = (index: number) => {
    setLines((prev) => prev.filter((_, i) => i !== index));
  };

  const handleCreatePO = async () => {
    if (!poId || !supplierId || !currency || !lines.length) return;

    setCreating(true);
    try {
      const payload: PurchaseOrderCreateInput = {
        po_id: poId,
        supplier_id: supplierId,
        currency,
        lines,
      };
      const res = await api.post<PurchaseOrderTaskResponse>(
        "/purchasing/purchase-orders",
        payload
      );
      setLastTask(res.data);
      setReceivePoId(poId);
    } catch (err) {
      console.error("Failed to create PO", err);
    } finally {
      setCreating(false);
    }
  };

  const handleReceivePO = async () => {
    if (!receivePoId) return;
    setReceiving(true);
    try {
      const res = await api.post<PurchaseOrderTaskResponse>(
        `/purchasing/purchase-orders/${encodeURIComponent(receivePoId)}/receive`
      );
      setLastTask(res.data);
    } catch (err) {
      console.error("Failed to receive PO", err);
    } finally {
      setReceiving(false);
    }
  };

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold tracking-tight">Purchasing</h2>

      <div className="grid gap-4 lg:grid-cols-2">
        {/* Create PO */}
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h3 className="mb-3 text-sm font-semibold text-slate-900">
            Create Purchase Order
          </h3>
          <div className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-600">
                  PO ID
                </label>
                <input
                  type="text"
                  value={poId}
                  onChange={(e) => setPoId(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600">
                  Supplier ID
                </label>
                <input
                  type="text"
                  value={supplierId}
                  onChange={(e) => setSupplierId(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600">
                Currency
              </label>
              <input
                type="text"
                value={currency}
                onChange={(e) => setCurrency(e.target.value)}
                className="mt-1 w-32 rounded-md border border-slate-300 px-3 py-1.5 text-sm"
              />
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-700">
                  Lines
                </span>
                <button
                  type="button"
                  onClick={handleAddLine}
                  className="text-xs text-slate-700 hover:text-slate-900"
                >
                  + Add line
                </button>
              </div>

              <div className="space-y-2">
                {lines.map((line, index) => (
                  <div
                    key={index}
                    className="grid grid-cols-3 items-end gap-2 rounded-lg border border-slate-100 bg-slate-50 px-3 py-2"
                  >
                    <div>
                      <label className="block text-xs font-medium text-slate-600">
                        Ingredient ID
                      </label>
                      <input
                        type="text"
                        value={line.ing_id}
                        onChange={(e) =>
                          handleLineChange(index, "ing_id", e.target.value)
                        }
                        className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1 text-xs"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-slate-600">
                        Qty ordered
                      </label>
                      <input
                        type="number"
                        min={1}
                        value={line.qty_ordered}
                        onChange={(e) =>
                          handleLineChange(index, "qty_ordered", e.target.value)
                        }
                        className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1 text-xs"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-slate-600">
                        Unit cost
                      </label>
                      <div className="flex items-center gap-1">
                        <input
                          type="number"
                          step="0.0001"
                          value={line.unit_cost}
                          onChange={(e) =>
                            handleLineChange(index, "unit_cost", e.target.value)
                          }
                          className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1 text-xs"
                        />
                        <button
                          type="button"
                          onClick={() => handleRemoveLine(index)}
                          className="mt-1 text-xs text-rose-600 hover:text-rose-700"
                        >
                          ✕
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <button
              type="button"
              onClick={handleCreatePO}
              disabled={creating || !lines.length}
              className="mt-2 inline-flex items-center rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-400"
            >
              {creating ? "Creating..." : "Create PO"}
            </button>
          </div>
        </div>

        {/* Receive PO */}
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h3 className="mb-3 text-sm font-semibold text-slate-900">
            Receive Purchase Order
          </h3>
          <div className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-600">
                PO ID
              </label>
              <input
                type="text"
                value={receivePoId}
                onChange={(e) => setReceivePoId(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
              />
            </div>
            <button
              type="button"
              onClick={handleReceivePO}
              disabled={receiving || !receivePoId}
              className="inline-flex items-center rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-emerald-300"
            >
              {receiving ? "Receiving..." : "Receive PO"}
            </button>

            {lastTask && (
              <div className="mt-3 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-800">
                <div className="flex items-center justify-between">
                  <span>Task ID:</span>
                  <span className="font-mono">{lastTask.task_id}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>PO ID:</span>
                  <span className="font-mono">{lastTask.po_id}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Status:</span>
                  <span className="font-semibold">{lastTask.status}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PurchasingPage;
