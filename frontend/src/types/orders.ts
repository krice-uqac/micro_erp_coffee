// src/types/orders.ts

import type { CatalogItem } from "./catalog";

export type OrderStatus = "PENDING" | "CONFIRMED" | "OUT_OF_STOCK" | "CANCELLED";

export interface OrderLineInput {
  item_id: string;
  quantity: number;
}

export interface OrderCreateResponse {
  task_id: string;
  order_id: string;
  status: "QUEUED" | OrderStatus;
}

export interface OrderLineDetail {
  item_id: string;
  quantity: number;
  item_name?: string;
  item_price?: number;
  item_size?: string;
  item_cat?: string;
}

export interface OrderDetail {
  order_id: string;
  cust_name: string;
  in_or_out: "IN" | "OUT";
  status: OrderStatus;
  created_at?: string;
  total_amount?: number;
  lines: OrderLineDetail[];
}
