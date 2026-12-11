-- База данных «Складской учёт» с демонстрационными данными.
-- Импорт в phpMyAdmin: вкладка «Импорт» → выберите этот файл → «Вперёд».
-- Будет создана база warehouse (если её нет) с таблицами products, movements и представлением inventory.
-- Сформировано: 11.12.2026 17:02

SET NAMES utf8mb4;
CREATE DATABASE IF NOT EXISTS `warehouse` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `warehouse`;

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

-- Демонстрационные данные (добавляются, только если таблицы пустые)
INSERT IGNORE INTO products (id, sku, name, category, minimum, created_at) VALUES
(1, 'WH-101', 'Коробка S', 'Упаковка', 20, '2026-12-11 17:02:16'),
(2, 'WH-102', 'Скотч упаковочный', 'Упаковка', 15, '2026-12-11 17:02:16'),
(3, 'WH-103', 'Стрейч-плёнка', 'Упаковка', 10, '2026-12-11 17:02:16'),
(4, 'WH-201', 'Этикетки 58 × 40', 'Маркировка', 25, '2026-12-11 17:02:16'),
(5, 'WH-202', 'Маркер перманентный', 'Маркировка', 10, '2026-12-11 17:02:16'),
(6, 'WH-301', 'Перчатки рабочие', 'Инвентарь', 12, '2026-12-11 17:02:16'),
(7, 'WH-302', 'Нож канцелярский', 'Инвентарь', 5, '2026-12-11 17:02:16');
INSERT IGNORE INTO movements (id, product_id, kind, quantity, recorded_at, note, request_id) VALUES
(1, 1, 'in', 100, '2026-12-05 09:00:00', 'Демонстрационная операция', 'demo-WH-101-0'),
(2, 1, 'out', 12, '2026-12-07 10:00:00', 'Демонстрационная операция', 'demo-WH-101-1'),
(3, 1, 'out', 16, '2026-12-11 11:00:00', 'Демонстрационная операция', 'demo-WH-101-2'),
(4, 1, 'in', 24, '2026-12-09 12:00:00', 'Демонстрационная операция', 'demo-WH-101-3'),
(5, 2, 'in', 60, '2026-12-06 09:07:00', 'Демонстрационная операция', 'demo-WH-102-0'),
(6, 2, 'out', 17, '2026-12-08 10:07:00', 'Демонстрационная операция', 'demo-WH-102-1'),
(7, 2, 'out', 8, '2026-12-10 11:07:00', 'Демонстрационная операция', 'demo-WH-102-2'),
(8, 3, 'in', 30, '2026-12-05 09:14:00', 'Демонстрационная операция', 'demo-WH-103-0'),
(9, 3, 'out', 8, '2026-12-06 10:14:00', 'Демонстрационная операция', 'demo-WH-103-1'),
(10, 3, 'out', 14, '2026-12-09 11:14:00', 'Демонстрационная операция', 'demo-WH-103-2'),
(11, 4, 'in', 120, '2026-12-05 09:21:00', 'Демонстрационная операция', 'demo-WH-201-0'),
(12, 4, 'out', 18, '2026-12-07 10:21:00', 'Демонстрационная операция', 'demo-WH-201-1'),
(13, 4, 'out', 12, '2026-12-10 11:21:00', 'Демонстрационная операция', 'demo-WH-201-2'),
(14, 5, 'in', 40, '2026-12-06 09:28:00', 'Демонстрационная операция', 'demo-WH-202-0'),
(15, 5, 'out', 9, '2026-12-08 10:28:00', 'Демонстрационная операция', 'demo-WH-202-1'),
(16, 5, 'out', 5, '2026-12-11 11:28:00', 'Демонстрационная операция', 'demo-WH-202-2'),
(17, 6, 'in', 50, '2026-12-07 09:35:00', 'Демонстрационная операция', 'demo-WH-301-0'),
(18, 6, 'out', 18, '2026-12-09 10:35:00', 'Демонстрационная операция', 'demo-WH-301-1'),
(19, 6, 'out', 10, '2026-12-11 11:35:00', 'Демонстрационная операция', 'demo-WH-301-2'),
(20, 7, 'in', 15, '2026-12-05 09:42:00', 'Демонстрационная операция', 'demo-WH-302-0'),
(21, 7, 'out', 6, '2026-12-08 10:42:00', 'Демонстрационная операция', 'demo-WH-302-1'),
(22, 7, 'out', 9, '2026-12-10 11:42:00', 'Демонстрационная операция', 'demo-WH-302-2');
