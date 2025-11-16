// src/types/purchasing.ts

export interface PurchaseOrderLineInput {
  ing_id: string;
  qty_ordered: number;
  unit_cost: number;
}

export interface PurchaseOrderCreateInput {
  po_id: string;
  supplier_id: string;
  currency: string;
  lines: PurchaseOrderLineInput[];
}

export interface PurchaseOrderTaskResponse {
  task_id: string;
  po_id: string;
  status: string;
}
