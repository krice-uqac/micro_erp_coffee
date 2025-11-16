SET search_path TO coffee, public;

CREATE INDEX IF NOT EXISTS ix_orders_order_id ON orders(order_id);
CREATE INDEX IF NOT EXISTS ix_orders_created_at ON orders(created_at);
CREATE UNIQUE INDEX IF NOT EXISTS uq_recipe_item_id ON recipe (recipe_id, ing_id);
CREATE INDEX IF NOT EXISTS ix_rota_date ON rota(date);