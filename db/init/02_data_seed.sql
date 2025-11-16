SET search_path TO coffee, public;

-- 1) Ingredients
COPY ingredients (ing_id, ing_name, ing_weight, ing_meas, ing_price)
FROM '/csv/ingredients.csv'
WITH (FORMAT csv, HEADER true);

-- 2) Items
COPY items (item_id, sku, item_name, item_cat, item_size, item_price)
FROM '/csv/items.csv'
WITH (FORMAT csv, HEADER true);

-- 3) Inventory  (FK -> ingredients)
COPY inventory (inv_id, ing_id, quantity)
FROM '/csv/inventory.csv'
WITH (FORMAT csv, HEADER true);

-- 4) Staff
COPY staff (staff_id, first_name, last_name, position, sal_per_hour)
FROM '/csv/staff.csv'
WITH (FORMAT csv, HEADER true);

-- 5) Shift
COPY shift (shift_id, day_of_week, start_time, end_time)
FROM '/csv/shift.csv'
WITH (FORMAT csv, HEADER true);

-- 6) Recipe (FK -> items.sku, ingredients.ing_id)
COPY recipe (row_id, recipe_id, ing_id, quantity)
FROM '/csv/recipe.csv'
WITH (FORMAT csv, HEADER true);

-- 7) Rota (FK -> shift, staff)
COPY rota (row_id, rota_id, date, shift_id, staff_id)
FROM '/csv/rota.csv'
WITH (FORMAT csv, HEADER true);