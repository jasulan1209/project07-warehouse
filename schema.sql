-- Схема базы данных «Складской учёт» для MySQL 8 / MariaDB 10.4+ (XAMPP, OpenServer, Docker).
-- Приложение выполняет этот файл само при запуске. Его также можно импортировать
-- в phpMyAdmin: выберите базу данных, вкладка «Импорт» → файл schema.sql.

-- Справочник товаров
CREATE TABLE IF NOT EXISTS products (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Номер товара',
    sku VARCHAR(32) NOT NULL COMMENT 'Артикул (уникальный)',
    name VARCHAR(100) NOT NULL COMMENT 'Название',
    category VARCHAR(60) NOT NULL COMMENT 'Категория',
    minimum INT NOT NULL DEFAULT 0 COMMENT 'Минимальный остаток, шт.',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Когда добавлен',
    PRIMARY KEY (id),
    UNIQUE KEY uq_products_sku (sku),
    CONSTRAINT chk_products_minimum CHECK (minimum BETWEEN 0 AND 1000000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Товары';

-- Журнал движения: каждое поступление и списание
CREATE TABLE IF NOT EXISTS movements (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Номер операции',
    product_id INT UNSIGNED NOT NULL COMMENT 'Товар',
    kind ENUM('in', 'out') NOT NULL COMMENT 'in — поступление, out — списание',
    quantity INT NOT NULL COMMENT 'Количество, шт.',
    recorded_at DATETIME NOT NULL COMMENT 'Дата и время операции',
    note VARCHAR(240) NOT NULL DEFAULT '' COMMENT 'Комментарий',
    request_id CHAR(36) NOT NULL COMMENT 'UUID запроса: защита от двойной отправки',
    PRIMARY KEY (id),
    UNIQUE KEY uq_movements_request (request_id),
    KEY idx_movements_product (product_id),
    KEY idx_movements_date (recorded_at),
    CONSTRAINT fk_movements_product FOREIGN KEY (product_id)
        REFERENCES products (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_movements_quantity CHECK (quantity BETWEEN 1 AND 1000000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Движение товаров';

-- Представление «остатки»: остаток = сумма поступлений − сумма списаний.
-- Остаток нигде не хранится отдельно, поэтому всегда совпадает с журналом.
CREATE OR REPLACE VIEW inventory AS
SELECT p.id, p.sku, p.name, p.category, p.minimum,
       CAST(COALESCE(SUM(CASE m.kind WHEN 'in' THEN m.quantity ELSE -m.quantity END), 0) AS SIGNED) AS stock
FROM products p
LEFT JOIN movements m ON m.product_id = p.id
GROUP BY p.id, p.sku, p.name, p.category, p.minimum;
