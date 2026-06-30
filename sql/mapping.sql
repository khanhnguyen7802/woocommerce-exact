CREATE TABLE IF NOT EXISTS item_product_mapping (
    item_id UUID PRIMARY KEY,
    item_code TEXT,
    sku TEXT,
    product_id BIGINT
);

INSERT INTO item_product_mapping (
    item_id,
    item_code,
    sku,
    product_id
)
SELECT
    i.item_id,
    i.item_code,
    p.sku,
    p.product_id
FROM item i
JOIN product p
    ON i.item_code = p.sku
WHERE i.item_id IS NOT NULL
ON CONFLICT (item_id)
DO UPDATE SET
    item_code = EXCLUDED.item_code,
    sku = EXCLUDED.sku,
    product_id = EXCLUDED.product_id;