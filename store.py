from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from pathlib import Path
import re
import sqlite3


SCHEMA = Path(__file__).with_name('schema.sql')
MAX_QUANTITY = 1_000_000


class InputError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def text_field(data, key, label, limit, required=True):
    value = data.get(key, '')
    if not isinstance(value, str) or len(value.strip()) > limit:
        raise InputError(f'Поле «{label}» должно содержать до {limit} символов.')
    value = value.strip()
    if required and not value:
        raise InputError(f'Заполните поле «{label}».')
    return value


def int_field(data, key, label, minimum=1, maximum=MAX_QUANTITY):
    value = data.get(key)
    if type(value) is not int or not minimum <= value <= maximum:
        raise InputError(f'Поле «{label}» должно быть целым числом от {minimum} до {maximum}.')
    return value


def report_period(start, end):
    today = date.today()
    try:
        first = date.fromisoformat(start) if start else today - timedelta(days=6)
        last = date.fromisoformat(end) if end else today
    except ValueError as exc:
        raise InputError('Введите даты в формате ГГГГ-ММ-ДД.') from exc
    if last < first or (last - first).days >= 366:
        raise InputError('Выберите период от 1 до 366 дней. Дата начала должна предшествовать дате окончания или совпадать с ней.')
    return first, last


class Warehouse:
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def connection(self, write=False, snapshot=False):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            db.execute('PRAGMA foreign_keys = ON')
            db.create_function('casefold', 1, str.casefold, deterministic=True)
            if write or snapshot:
                db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def initialize(self, demo=False):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript(SCHEMA.read_text(encoding='utf-8'))
        if demo:
            self.seed_demo()

    def seed_demo(self):
        now = datetime.now().replace(microsecond=0)
        products = [
            ('WH-101', 'Коробка S', 'Упаковка', 20, 100, [(4, 12), (0, 16)]),
            ('WH-102', 'Скотч упаковочный', 'Упаковка', 15, 60, [(3, 17), (1, 8)]),
            ('WH-103', 'Стрейч-плёнка', 'Упаковка', 10, 30, [(5, 8), (2, 14)]),
            ('WH-201', 'Этикетки 58 × 40', 'Маркировка', 25, 120, [(4, 18), (1, 12)]),
            ('WH-202', 'Маркер перманентный', 'Маркировка', 10, 40, [(3, 9), (0, 5)]),
            ('WH-301', 'Перчатки рабочие', 'Инвентарь', 12, 50, [(2, 18), (0, 10)]),
            ('WH-302', 'Нож канцелярский', 'Инвентарь', 5, 15, [(3, 6), (1, 9)]),
        ]
        with self.connection(write=True) as db:
            if db.execute('SELECT 1 FROM products LIMIT 1').fetchone():
                return
            for index, (sku, name, category, minimum, received, outflows) in enumerate(products):
                product_id = db.execute(
                    'INSERT INTO products(sku, name, category, minimum) VALUES (?, ?, ?, ?)',
                    (sku, name, category, minimum),
                ).lastrowid
                arrival = max(6 - index % 3, max(days for days, _ in outflows) + 1)
                entries = [(arrival, 'in', received)]
                entries += [(days, 'out', qty) for days, qty in outflows]
                if sku == 'WH-101':
                    entries.append((2, 'in', 24))
                for number, (days, kind, quantity) in enumerate(entries):
                    scheduled = datetime.combine(now.date() - timedelta(days=days), time(9 + number, index * 7))
                    happened = min(scheduled, now)
                    db.execute(
                        'INSERT INTO movements(product_id, kind, quantity, recorded_at, note, request_id) VALUES (?, ?, ?, ?, ?, ?)',
                        (product_id, kind, quantity, happened.isoformat(), 'Демонстрационная операция', f'demo-{sku}-{number}'),
                    )

    def add_product(self, data):
        sku = text_field(data, 'sku', 'Артикул', 32).upper()
        if not re.fullmatch(r'[A-ZА-ЯЁ0-9._-]{1,32}', sku):
            raise InputError('Для артикула используйте буквы, цифры, точку, дефис или подчёркивание.')
        name = text_field(data, 'name', 'Название', 100)
        category = text_field(data, 'category', 'Категория', 60)
        minimum = int_field(data, 'minimum', 'Минимальный остаток', minimum=0)
        with self.connection(write=True) as db:
            if db.execute('SELECT 1 FROM products WHERE sku = ?', (sku,)).fetchone():
                raise InputError('Товар с таким артикулом уже есть.', 409)
            item_id = db.execute(
                'INSERT INTO products(sku, name, category, minimum) VALUES (?, ?, ?, ?)',
                (sku, name, category, minimum),
            ).lastrowid
        return {'id': item_id}

    def add_movement(self, data):
        product_id = int_field(data, 'product_id', 'Товар', maximum=2**63 - 1)
        kind = data.get('kind')
        if kind not in ('in', 'out'):
            raise InputError('Выберите поступление или списание.')
        quantity = int_field(data, 'quantity', 'Количество')
        note = text_field(data, 'note', 'Комментарий', 240, required=False)
        request_id = text_field(data, 'request_id', 'Идентификатор операции', 36)
        if not re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', request_id):
            raise InputError('Некорректный идентификатор операции.')

        with self.connection(write=True) as db:
            previous = db.execute('SELECT * FROM movements WHERE request_id = ?', (request_id,)).fetchone()
            if previous:
                fields = ('product_id', 'kind', 'quantity', 'note')
                if tuple(previous[field] for field in fields) != (product_id, kind, quantity, note):
                    raise InputError('Этот идентификатор уже использован для другой операции.', 409)
                return {'id': previous['id'], 'replayed': True}

            product = db.execute('SELECT stock FROM inventory WHERE id = ?', (product_id,)).fetchone()
            if product is None:
                raise InputError('Товар не найден.', 404)
            stock = product['stock']
            if kind == 'out' and quantity > stock:
                raise InputError(f'Недостаточно товара. Доступно {stock} шт.', 409)
            movement_id = db.execute(
                'INSERT INTO movements(product_id, kind, quantity, recorded_at, note, request_id) VALUES (?, ?, ?, ?, ?, ?)',
                (product_id, kind, quantity, datetime.now().isoformat(timespec='seconds'), note, request_id),
            ).lastrowid
        return {'id': movement_id, 'replayed': False}

    def inventory(self, query='', status='all'):
        if status not in ('all', 'normal', 'low', 'empty'):
            raise InputError('Неизвестный фильтр остатков.')
        with self.connection(snapshot=True) as db:
            summary = db.execute('''
                SELECT COUNT(*) AS products, COALESCE(SUM(stock), 0) AS units,
                       COUNT(CASE WHEN stock > 0 AND stock <= minimum THEN 1 END) AS low,
                       COUNT(CASE WHEN stock = 0 THEN 1 END) AS empty
                FROM inventory
            ''').fetchone()
            rows = db.execute('''
                SELECT *, CASE WHEN stock = 0 THEN 'empty' WHEN stock <= minimum THEN 'low' ELSE 'normal' END AS status
                FROM inventory
                WHERE (instr(casefold(sku), ?) > 0 OR instr(casefold(name), ?) > 0 OR instr(casefold(category), ?) > 0)
                ORDER BY sku
            ''', (query.strip().casefold(),) * 3)
            products = [dict(row) for row in rows if status == 'all' or row['status'] == status]
        return {'summary': dict(summary), 'products': products}

    def movements(self, start, end, kind='all'):
        first, last = report_period(start, end)
        if kind not in ('all', 'in', 'out'):
            raise InputError('Неизвестный тип операции.')
        with self.connection() as db:
            rows = db.execute('''
                SELECT m.id, m.kind, m.quantity, m.recorded_at, m.note, p.sku, p.name
                FROM movements m JOIN products p ON p.id = m.product_id
                WHERE m.recorded_at BETWEEN ? AND ? AND (? = 'all' OR m.kind = ?)
                ORDER BY m.recorded_at DESC, m.id DESC
            ''', (f'{first}T00:00:00', f'{last}T23:59:59', kind, kind))
            return [dict(row) for row in rows]

    def report(self, start, end):
        first, last = report_period(start, end)
        opening = f'{first}T00:00:00'
        closing = f'{last}T23:59:59'
        with self.connection(snapshot=True) as db:
            rows = db.execute('''
                SELECT p.sku, p.name, p.category,
                    SUM(CASE WHEN m.recorded_at < :opening THEN CASE m.kind WHEN 'in' THEN m.quantity ELSE -m.quantity END ELSE 0 END) AS opening,
                    SUM(CASE WHEN m.recorded_at >= :opening AND m.kind = 'in' THEN m.quantity ELSE 0 END) AS received,
                    SUM(CASE WHEN m.recorded_at >= :opening AND m.kind = 'out' THEN m.quantity ELSE 0 END) AS written_off
                FROM products p LEFT JOIN movements m ON m.product_id = p.id AND m.recorded_at <= :closing
                GROUP BY p.id ORDER BY p.sku
            ''', {'opening': opening, 'closing': closing})
            products = [dict(row) for row in rows]
            daily_rows = db.execute('''
                SELECT substr(recorded_at, 1, 10) AS day,
                    SUM(CASE WHEN kind = 'in' THEN quantity ELSE 0 END) AS received,
                    SUM(CASE WHEN kind = 'out' THEN quantity ELSE 0 END) AS written_off,
                    COUNT(*) AS operations
                FROM movements WHERE recorded_at BETWEEN ? AND ? GROUP BY day ORDER BY day
            ''', (opening, closing))
            by_date = {row['day']: dict(row) for row in daily_rows}

        for product in products:
            product['closing'] = product['opening'] + product['received'] - product['written_off']
        days = []
        for offset in range((last - first).days + 1):
            day = (first + timedelta(days=offset)).isoformat()
            days.append(by_date.get(day, {'day': day, 'received': 0, 'written_off': 0, 'operations': 0}))
        summary = {field: sum(product[field] for product in products) for field in ('opening', 'received', 'written_off', 'closing')}
        summary['operations'] = sum(day['operations'] for day in days)
        return {'start': first.isoformat(), 'end': last.isoformat(), 'summary': summary, 'days': days, 'products': products}
