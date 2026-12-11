from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from decimal import Decimal
import os
from pathlib import Path
import re

import pymysql
from pymysql.constants import ER
from pymysql.cursors import DictCursor


SCHEMA = Path(__file__).with_name('schema.sql')
DEFAULTS = {  # Значения по умолчанию подходят для XAMPP / OpenServer
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '',
    'database': 'warehouse',
}
MAX_QUANTITY = 1_000_000


def admin_url(host):
    """Адрес phpMyAdmin для кнопки в шапке: из PHPMYADMIN_URL, а для локальной базы — как в XAMPP."""
    url = os.environ.get('PHPMYADMIN_URL', '').strip()
    if url:
        return url if re.match(r'https?://', url) else ''
    return 'http://localhost/phpmyadmin/' if host in ('127.0.0.1', 'localhost') else ''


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


def like_pattern(query):
    """Шаблон для LIKE: поиск подстроки; символы % и _ экранируются и ищутся буквально."""
    return '%' + re.sub(r'([\\%_])', r'\\\1', query.strip()) + '%'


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


def mysql_config(**overrides):
    """Параметры подключения: значения по умолчанию ← переменные MYSQL_* ← аргументы."""
    config = dict(DEFAULTS)
    for key in config:
        value = os.environ.get(f'MYSQL_{key.upper()}')
        if value is not None:
            config[key] = value
    config.update({key: value for key, value in overrides.items() if value is not None})
    config['port'] = int(config['port'])
    if not re.fullmatch(r'[A-Za-z0-9_]{1,64}', config['database']):
        raise ValueError('Имя базы данных: латинские буквы, цифры и подчёркивание.')
    return config


def plain(row):
    """Переводит значения MySQL в типы, понятные JSON: Decimal → int, дата → строка ISO."""
    result = {}
    for key, value in row.items():
        if isinstance(value, Decimal):
            value = int(value)
        elif isinstance(value, (datetime, date)):
            value = value.isoformat()
        result[key] = value
    return result


class Database:
    """Тонкая обёртка над соединением PyMySQL: db.execute(sql, params) возвращает курсор."""

    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=None):
        cursor = self.connection.cursor()
        cursor.execute(sql, params)
        return cursor


class Warehouse:
    def __init__(self, config=None):
        self.config = mysql_config(**(config or {}))

    @property
    def database(self):
        return self.config['database']

    def connect(self, with_database=True):
        options = dict(self.config)
        if not with_database:
            options.pop('database')
        return pymysql.connect(**options, charset='utf8mb4', cursorclass=DictCursor,
                               autocommit=True, connect_timeout=5)

    def status(self):
        """Сведения для панели подключения: какая СУБД и какая база отвечают."""
        with self.connection() as db:
            row = db.execute('SELECT VERSION() AS version, DATABASE() AS name').fetchone()
        version = row['version']
        return {
            'server': 'MariaDB' if 'mariadb' in version.lower() else 'MySQL',
            'version': version.split('-')[0],
            'database': row['name'],
            'admin_url': admin_url(self.config['host']),
        }

    @contextmanager
    def connection(self, write=False, snapshot=False):
        """Одно соединение на запрос.

        write=True — транзакция READ COMMITTED: после блокировки строки товара
        (SELECT … FOR UPDATE) запрос видит операции, которые уже зафиксировали другие.
        snapshot=True — согласованный снимок: все запросы отчёта видят одно состояние.
        """
        connection = self.connect()
        db = Database(connection)
        try:
            if write:
                db.execute('SET TRANSACTION ISOLATION LEVEL READ COMMITTED')
                connection.begin()
            elif snapshot:
                db.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
                db.execute('START TRANSACTION WITH CONSISTENT SNAPSHOT')
            yield db
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self, demo=False):
        """Создаёт базу данных, таблицы и представление, если их ещё нет."""
        server = self.connect(with_database=False)
        try:
            with server.cursor() as cursor:
                cursor.execute(f'CREATE DATABASE IF NOT EXISTS `{self.database}` '
                               'CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
        finally:
            server.close()
        script = '\n'.join(line for line in SCHEMA.read_text(encoding='utf-8').splitlines()
                           if not line.lstrip().startswith('--'))
        with self.connection() as db:
            for statement in script.split(';'):
                if statement.strip():
                    db.execute(statement)
        if demo:
            self.seed_demo()

    def drop(self):
        """Удаляет базу данных целиком (используется в тестах)."""
        server = self.connect(with_database=False)
        try:
            with server.cursor() as cursor:
                cursor.execute(f'DROP DATABASE IF EXISTS `{self.database}`')
        finally:
            server.close()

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
                    'INSERT INTO products(sku, name, category, minimum) VALUES (%s, %s, %s, %s)',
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
                        'INSERT INTO movements(product_id, kind, quantity, recorded_at, note, request_id) VALUES (%s, %s, %s, %s, %s, %s)',
                        (product_id, kind, quantity, happened, 'Демонстрационная операция', f'demo-{sku}-{number}'),
                    )

    @staticmethod
    def product_fields(data):
        """Проверяет поля карточки товара (общие для добавления и изменения)."""
        sku = text_field(data, 'sku', 'Артикул', 32).upper()
        if not re.fullmatch(r'[A-ZА-ЯЁ0-9._-]{1,32}', sku):
            raise InputError('Для артикула используйте буквы, цифры, точку, дефис или подчёркивание.')
        name = text_field(data, 'name', 'Название', 100)
        category = text_field(data, 'category', 'Категория', 60)
        minimum = int_field(data, 'minimum', 'Минимальный остаток', minimum=0)
        return sku, name, category, minimum

    def add_product(self, data):
        sku, name, category, minimum = self.product_fields(data)
        with self.connection(write=True) as db:
            if db.execute('SELECT 1 FROM products WHERE sku = %s', (sku,)).fetchone():
                raise InputError('Товар с таким артикулом уже есть.', 409)
            try:
                item_id = db.execute(
                    'INSERT INTO products(sku, name, category, minimum) VALUES (%s, %s, %s, %s)',
                    (sku, name, category, minimum),
                ).lastrowid
            except pymysql.IntegrityError as exc:  # тот же артикул добавили одновременно
                if exc.args[0] == ER.DUP_ENTRY:
                    raise InputError('Товар с таким артикулом уже есть.', 409) from exc
                raise
        return {'id': item_id}

    def update_product(self, product_id, data):
        """Изменяет карточку товара: артикул, название, категорию и минимальный остаток.

        Журнал операций не меняется, поэтому остаток после правки остаётся прежним,
        а статус («В норме» / «Низкий остаток») пересчитается по новому минимуму.
        """
        sku, name, category, minimum = self.product_fields(data)
        with self.connection(write=True) as db:
            if db.execute('SELECT id FROM products WHERE id = %s FOR UPDATE', (product_id,)).fetchone() is None:
                raise InputError('Товар не найден.', 404)
            if db.execute('SELECT 1 FROM products WHERE sku = %s AND id <> %s', (sku, product_id)).fetchone():
                raise InputError('Товар с таким артикулом уже есть.', 409)
            try:
                db.execute('UPDATE products SET sku = %s, name = %s, category = %s, minimum = %s WHERE id = %s',
                           (sku, name, category, minimum, product_id))
            except pymysql.IntegrityError as exc:
                if exc.args[0] == ER.DUP_ENTRY:
                    raise InputError('Товар с таким артикулом уже есть.', 409) from exc
                raise
        return {'id': product_id}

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
            # Блокируем строку товара: два списания одного товара выполняются строго по очереди.
            if db.execute('SELECT id FROM products WHERE id = %s FOR UPDATE', (product_id,)).fetchone() is None:
                raise InputError('Товар не найден.', 404)
            previous = db.execute('SELECT * FROM movements WHERE request_id = %s', (request_id,)).fetchone()
            if previous:
                fields = ('product_id', 'kind', 'quantity', 'note')
                if tuple(previous[field] for field in fields) != (product_id, kind, quantity, note):
                    raise InputError('Этот идентификатор уже использован для другой операции.', 409)
                return {'id': previous['id'], 'replayed': True}

            stock = db.execute('SELECT stock FROM inventory WHERE id = %s', (product_id,)).fetchone()['stock']
            if kind == 'out' and quantity > stock:
                raise InputError(f'Недостаточно товара. Доступно {stock} шт.', 409)
            try:
                movement_id = db.execute(
                    'INSERT INTO movements(product_id, kind, quantity, recorded_at, note, request_id) VALUES (%s, %s, %s, %s, %s, %s)',
                    (product_id, kind, quantity, datetime.now().replace(microsecond=0), note, request_id),
                ).lastrowid
            except pymysql.IntegrityError as exc:  # тот же request_id пришёл для другого товара
                if exc.args[0] == ER.DUP_ENTRY:
                    raise InputError('Этот идентификатор уже использован для другой операции.', 409) from exc
                raise
        return {'id': movement_id, 'replayed': False}

    def inventory(self, query='', status='all'):
        if status not in ('all', 'normal', 'low', 'empty'):
            raise InputError('Неизвестный фильтр остатков.')
        # Поиск без учёта регистра: так работает сравнение utf8mb4_unicode_ci.
        # Символы % и _ экранируются, чтобы искались буквально.
        pattern = like_pattern(query)
        with self.connection(snapshot=True) as db:
            summary = db.execute('''
                SELECT COUNT(*) AS products, COALESCE(SUM(stock), 0) AS units,
                       COUNT(CASE WHEN stock > 0 AND stock <= minimum THEN 1 END) AS low,
                       COUNT(CASE WHEN stock = 0 THEN 1 END) AS `empty`
                FROM inventory
            ''').fetchone()
            rows = db.execute('''
                SELECT *, CASE WHEN stock = 0 THEN 'empty' WHEN stock <= minimum THEN 'low' ELSE 'normal' END AS status
                FROM inventory
                WHERE sku LIKE %s OR name LIKE %s OR category LIKE %s
                ORDER BY sku
            ''', (pattern,) * 3)
            products = [plain(row) for row in rows if status == 'all' or row['status'] == status]
        return {'summary': plain(summary), 'products': products}

    def movements(self, start, end, kind='all', query=''):
        first, last = report_period(start, end)
        if kind not in ('all', 'in', 'out'):
            raise InputError('Неизвестный тип операции.')
        if len(query) > 100:
            raise InputError('Поисковый запрос слишком длинный.')
        pattern = like_pattern(query)
        with self.connection() as db:
            rows = db.execute('''
                SELECT m.id, m.kind, m.quantity, m.recorded_at, m.note, p.sku, p.name
                FROM movements m JOIN products p ON p.id = m.product_id
                WHERE m.recorded_at BETWEEN %s AND %s AND (%s = 'all' OR m.kind = %s)
                  AND (p.sku LIKE %s OR p.name LIKE %s)
                ORDER BY m.recorded_at DESC, m.id DESC
            ''', (datetime.combine(first, time.min), datetime.combine(last, time(23, 59, 59)), kind, kind, pattern, pattern))
            return [plain(row) for row in rows]

    def report(self, start, end):
        first, last = report_period(start, end)
        opening = datetime.combine(first, time.min)
        closing = datetime.combine(last, time(23, 59, 59))
        with self.connection(snapshot=True) as db:
            rows = db.execute('''
                SELECT p.sku, p.name, p.category,
                    SUM(CASE WHEN m.recorded_at < %(opening)s THEN CASE m.kind WHEN 'in' THEN m.quantity ELSE -m.quantity END ELSE 0 END) AS opening,
                    SUM(CASE WHEN m.recorded_at >= %(opening)s AND m.kind = 'in' THEN m.quantity ELSE 0 END) AS received,
                    SUM(CASE WHEN m.recorded_at >= %(opening)s AND m.kind = 'out' THEN m.quantity ELSE 0 END) AS written_off
                FROM products p LEFT JOIN movements m ON m.product_id = p.id AND m.recorded_at <= %(closing)s
                GROUP BY p.id, p.sku, p.name, p.category ORDER BY p.sku
            ''', {'opening': opening, 'closing': closing})
            products = [plain(row) for row in rows]
            daily_rows = db.execute('''
                SELECT DATE(recorded_at) AS day,
                    SUM(CASE WHEN kind = 'in' THEN quantity ELSE 0 END) AS received,
                    SUM(CASE WHEN kind = 'out' THEN quantity ELSE 0 END) AS written_off,
                    COUNT(*) AS operations
                FROM movements WHERE recorded_at BETWEEN %s AND %s GROUP BY DATE(recorded_at) ORDER BY day
            ''', (opening, closing))
            by_date = {row['day']: row for row in map(plain, daily_rows)}

        for product in products:
            product['closing'] = product['opening'] + product['received'] - product['written_off']
        days = []
        for offset in range((last - first).days + 1):
            day = (first + timedelta(days=offset)).isoformat()
            days.append(by_date.get(day, {'day': day, 'received': 0, 'written_off': 0, 'operations': 0}))
        summary = {field: sum(product[field] for product in products) for field in ('opening', 'received', 'written_off', 'closing')}
        summary['operations'] = sum(day['operations'] for day in days)
        return {'start': first.isoformat(), 'end': last.isoformat(), 'summary': summary, 'days': days, 'products': products}
