// frontend/src/types/inventory.ts

export interface InventoryRow {
  inv_id: string;
  ing_id: string;
  quantity: number;
  avg_unit_cost: number | null;
}