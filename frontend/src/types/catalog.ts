// src/types/catalog.ts

export interface CatalogItem {
  item_id: string;
  sku: string;
  item_name: string;
  item_cat: string;
  item_size: string;
  item_price: number | string;
}

export interface IngredientRecipeLine {
  ing_id: string;
  quantity: number;
  meas?: string;
  ing_name?: string;
}

export interface RecipeBySkuResponse {
  [sku: string]: IngredientRecipeLine[];
}
