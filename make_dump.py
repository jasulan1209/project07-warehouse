"""Создаёт database/warehouse_demo.sql — готовую базу с демо-данными для импорта в phpMyAdmin."""
from datetime import datetime
from pathlib import Path

from store import SCHEMA, Warehouse

TARGET = Path(__file__).with_name('database') / 'warehouse_demo.sql'


def literal(value):
    if value is None:
        return 'NULL'
    if isinstance(value, int):
        return str(value)
    if isinstance(value, datetime):
        value = value.strftime('%Y-%m-%d %H:%M:%S')
    return "'" + str(value).replace('\\', '\\\\').replace("'", "''") + "'"


def main():
    source = Warehouse({'database': 'warehouse_dump_tmp'})
    source.drop()
    source.initialize(demo=True)
    try:
        with source.connection() as db:
            products = db.execute('SELECT id, sku, name, category, minimum, created_at FROM products ORDER BY id').fetchall()
            movements = db.execute('SELECT id, product_id, kind, quantity, recorded_at, note, request_id FROM movements ORDER BY id').fetchall()
    finally:
        source.drop()
    lines = [
        '-- База данных «Складской учёт» с демонстрационными данными.',
        '-- Импорт в phpMyAdmin: вкладка «Импорт» → выберите этот файл → «Вперёд».',
        '-- Будет создана база warehouse (если её нет) с таблицами products, movements и представлением inventory.',
        f'-- Сформировано: {datetime.now():%d.%m.%Y %H:%M}',
        '',
        'SET NAMES utf8mb4;',
        'CREATE DATABASE IF NOT EXISTS `warehouse` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;',
        'USE `warehouse`;',
        '',
        SCHEMA.read_text(encoding='utf-8').strip(),
        '',
        '-- Демонстрационные данные (добавляются, только если таблицы пустые)',
    ]
    for table, rows in (('products', products), ('movements', movements)):
        columns = ', '.join(rows[0])
        values = ',\n'.join('(' + ', '.join(literal(v) for v in row.values()) + ')' for row in rows)
        lines.append(f'INSERT IGNORE INTO {table} ({columns}) VALUES\n{values};')
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Готово: {TARGET} ({len(products)} товаров, {len(movements)} операций)')


if __name__ == '__main__':
    main()
