"""Автотесты складского учёта.

Нужен запущенный MySQL/MariaDB (например, из XAMPP). Каждый тест создаёт отдельную
временную базу warehouse_test_… и удаляет её после себя. Параметры подключения берутся
из переменных MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD (по умолчанию root без пароля).
Запуск: python -m unittest -v
"""
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import date, datetime, time, timedelta
from http.client import HTTPConnection
import io
import json
from threading import Thread
import unittest
from urllib.parse import urlencode
from uuid import uuid4

from app import WarehouseServer
import pymysql

from store import Warehouse


class WarehouseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            Warehouse().connect(with_database=False).close()
        except pymysql.MySQLError as exc:
            raise unittest.SkipTest(f'MySQL недоступен ({exc}). Запустите MySQL и повторите.')

    def setUp(self):
        self.warehouse = Warehouse({'database': f'warehouse_test_{uuid4().hex[:12]}'})
        self.warehouse.initialize()
        self.addCleanup(self.warehouse.drop)
        self.server = WarehouseServer(0, self.warehouse)
        worker = Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.02}, daemon=True)
        worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, path, data=None, method=None):
        connection = HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        try:
            if data is None:
                connection.request(method or 'GET', path)
            else:
                connection.request(method or 'POST', path, json.dumps(data).encode('utf-8'), {'Content-Type': 'application/json'})
            response = connection.getresponse()
            contents = response.read()
            if response.headers.get_content_type() == 'application/json':
                contents = json.loads(contents)
            return response.status, contents
        finally:
            connection.close()

    def create(self, sku='WH-900', name='Коробка XL', minimum=5):
        return self.call('/api/products', {'sku': sku, 'name': name, 'category': 'Упаковка', 'minimum': minimum})

    def movement(self, product, kind, quantity, token=None):
        return self.call('/api/movements', {
            'product_id': product, 'kind': kind, 'quantity': quantity, 'request_id': token or str(uuid4()),
        })

    def inventory(self, **params):
        return self.call('/api/inventory?' + urlencode(params))[1]

    def test_status(self):
        status, body = self.call('/api/status')
        self.assertEqual(status, 200)
        self.assertIn(body['server'], ('MySQL', 'MariaDB'))
        self.assertEqual(body['database'], self.warehouse.database)
        self.assertIn('admin_url', body)

    def test_create_search_and_duplicate_sku(self):
        self.assertEqual(self.create()[0], 201)
        self.assertEqual(self.create('wh-900')[0], 409)
        for term in ('короБКА', 'wh-900', 'упаковка'):
            self.assertEqual(len(self.inventory(q=term)['products']), 1)
        self.assertEqual(self.inventory(q='xyz')['products'], [])

    def test_receipt_writeoff_and_statuses(self):
        product = self.create()[1]['id']
        self.assertEqual(len(self.inventory(status='empty')['products']), 1)
        self.assertEqual(self.movement(product, 'in', 15)[0], 201)
        self.assertEqual(self.inventory(status='normal')['products'][0]['stock'], 15)
        self.assertEqual(self.movement(product, 'out', 10)[0], 201)
        self.assertEqual(self.inventory(status='low')['products'][0]['stock'], 5)
        self.assertEqual(self.movement(product, 'out', 5)[0], 201)
        self.assertEqual(self.inventory(status='empty')['products'][0]['stock'], 0)

    def test_invalid_quantity_and_insufficient_stock(self):
        product = self.create()[1]['id']
        self.movement(product, 'in', 4)
        for quantity in (0, -2, 1.5, True, 1_000_001):
            self.assertEqual(self.movement(product, 'out', quantity)[0], 400)
        self.assertEqual(self.movement(product, 'out', 5)[0], 409)
        self.assertEqual(self.movement(product + 1, 'in', 1)[0], 404)
        self.assertEqual(self.inventory()['products'][0]['stock'], 4)
        self.assertEqual(len(self.call('/api/movements')[1]), 1)

    def test_idempotent_replay_and_changed_request(self):
        product = self.create()[1]['id']
        token = str(uuid4())
        first = self.movement(product, 'in', 8, token)
        second = self.movement(product, 'in', 8, token)
        self.assertEqual((first[0], second[0]), (201, 200))
        self.assertEqual(first[1]['id'], second[1]['id'])
        self.assertEqual(self.movement(product, 'in', 7, token)[0], 409)
        self.assertEqual(self.inventory()['products'][0]['stock'], 8)

    def test_concurrent_writeoffs(self):
        product = self.create()[1]['id']
        self.movement(product, 'in', 10)
        with ThreadPoolExecutor(2) as workers:
            statuses = list(workers.map(lambda _: self.movement(product, 'out', 7)[0], range(2)))
        self.assertEqual(sorted(statuses), [201, 409])
        self.assertEqual(self.inventory()['products'][0]['stock'], 3)

    def test_report_and_csv(self):
        product = self.create()[1]['id']
        self.movement(product, 'in', 20)
        yesterday = date.today() - timedelta(days=1)
        with self.warehouse.connection(write=True) as db:
            db.execute('UPDATE movements SET recorded_at = %s', (datetime.combine(yesterday, time(23, 59, 59)),))
        self.movement(product, 'in', 9)
        self.movement(product, 'out', 4)
        params = urlencode({'start': str(date.today()), 'end': str(date.today())})
        status, report = self.call('/api/report?' + params)
        self.assertEqual(status, 200)
        self.assertEqual(report['summary'], {'opening': 20, 'received': 9, 'written_off': 4, 'closing': 25, 'operations': 2})
        self.assertEqual(self.call('/api/movements?' + params + '&kind=out')[1][0]['quantity'], 4)
        status, content = self.call('/api/report.csv?' + params)
        self.assertEqual(status, 200)
        self.assertTrue(content.startswith(b'\xef\xbb\xbf'))
        rows = list(csv.reader(io.StringIO(content.decode('utf-8-sig')), delimiter=';'))
        self.assertEqual(rows[2], ['WH-900', 'Коробка XL', 'Упаковка', '20', '9', '4', '25'])
        self.assertEqual(rows[-1][3:], ['20', '9', '4', '25'])

    def test_update_product_recomputes_status(self):
        product = self.create(minimum=5)[1]['id']
        self.create('WH-777', 'Другой товар')
        self.movement(product, 'in', 8)
        self.assertEqual(self.inventory(q='WH-900')['products'][0]['status'], 'normal')
        edit = {'sku': 'wh-900', 'name': 'Коробка XXL', 'category': 'Тара', 'minimum': 10}
        self.assertEqual(self.call(f'/api/products/{product}', edit, 'PUT')[0], 200)
        item = self.inventory(q='WH-900')['products'][0]
        self.assertEqual((item['name'], item['category'], item['minimum'], item['stock'], item['status']),
                         ('Коробка XXL', 'Тара', 10, 8, 'low'))
        self.assertEqual(self.call(f'/api/products/{product}', {**edit, 'sku': 'WH-777'}, 'PUT')[0], 409)
        self.assertEqual(self.call('/api/products/999999', edit, 'PUT')[0], 404)
        self.assertEqual(self.call(f'/api/products/{product}', {**edit, 'minimum': -1}, 'PUT')[0], 400)
        self.assertEqual(self.call('/api/products/abc', edit, 'PUT')[0], 404)

    def test_movement_search(self):
        first = self.create()[1]['id']
        second = self.create('WH-555', 'Скотч 100%')[1]['id']
        self.movement(first, 'in', 3)
        self.movement(second, 'in', 4)
        found = self.call('/api/movements?' + urlencode({'q': 'скотч'}))[1]
        self.assertEqual([row['sku'] for row in found], ['WH-555'])
        self.assertEqual(len(self.call('/api/movements?' + urlencode({'q': '100%'}))[1]), 1)
        self.assertEqual(len(self.call('/api/movements?' + urlencode({'q': '%'}))[1]), 1)
        self.assertEqual(len(self.call('/api/movements')[1]), 2)

    def test_invalid_report_dates(self):
        self.assertEqual(self.call('/api/report?start=invalid')[0], 400)
        self.assertEqual(self.call('/api/report?start=2026-02-01&end=2026-01-01')[0], 400)
        self.assertEqual(self.call('/api/report?start=2024-01-01&end=2025-03-01')[0], 400)

    def test_persistence_and_demo_seed(self):
        self.warehouse.initialize(demo=True)
        initial = self.inventory()['summary']
        reopened = Warehouse({'database': self.warehouse.database})
        reopened.initialize(demo=True)
        self.server.warehouse = reopened
        self.assertEqual(self.inventory()['summary'], initial)
        self.assertEqual((initial['products'], initial['low'], initial['empty']), (7, 1, 1))


if __name__ == '__main__':
    unittest.main()
