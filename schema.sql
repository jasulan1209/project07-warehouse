PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    minimum INTEGER NOT NULL CHECK (minimum BETWEEN 0 AND 1000000)
);

CREATE TABLE IF NOT EXISTS movements (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id),
    kind TEXT NOT NULL CHECK (kind IN ('in', 'out')),
    quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 1000000),
    recorded_at TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    request_id TEXT NOT NULL UNIQUE
);

CREATE INDEX IF NOT EXISTS movements_product ON movements(product_id);
CREATE INDEX IF NOT EXISTS movements_date ON movements(recorded_at);

CREATE VIEW IF NOT EXISTS inventory AS
SELECT p.*, COALESCE(SUM(CASE m.kind WHEN 'in' THEN m.quantity ELSE -m.quantity END), 0) AS stock
FROM products p LEFT JOIN movements m ON m.product_id = p.id
GROUP BY p.id;
