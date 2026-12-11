import argparse
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pymysql

from store import InputError, Warehouse


ROOT = Path(__file__).resolve().parent
WEB = ROOT / 'web' if (ROOT / 'web').is_dir() else ROOT
ASSETS = {
    '/': ('index.html', 'text/html; charset=utf-8'),
    '/style.css': ('style.css', 'text/css; charset=utf-8'),
    '/app.js': ('app.js', 'text/javascript; charset=utf-8'),
}


def report_csv(report):
    buffer = io.StringIO(newline='')
    writer = csv.writer(buffer, delimiter=';')
    writer.writerow(('Начало периода', report['start'], 'Конец периода', report['end']))
    writer.writerow(('Артикул', 'Товар', 'Категория', 'На начало, шт.', 'Поступило, шт.', 'Списано, шт.', 'На конец, шт.'))

    def spreadsheet_text(value):
        return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) else value

    for product in report['products']:
        labels = [spreadsheet_text(product[field]) for field in ('sku', 'name', 'category')]
        writer.writerow(labels + [product[field] for field in ('opening', 'received', 'written_off', 'closing')])
    writer.writerow(['Итого', '', ''] + [report['summary'][field] for field in ('opening', 'received', 'written_off', 'closing')])
    return buffer.getvalue().encode('utf-8-sig')


class WarehouseHandler(BaseHTTPRequestHandler):
    def respond(self, status, body, mime, filename=None):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                         "font-src https://fonts.gstatic.com; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'")
        if filename:
            self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(body)

    def json_response(self, status, data):
        self.respond(status, json.dumps(data, ensure_ascii=False).encode('utf-8'), 'application/json; charset=utf-8')

    def check_host(self):
        if self.server.public:
            origin = self.headers.get('Origin')
            if origin and urlsplit(origin).netloc != self.headers.get('Host'):
                raise InputError('Запрос должен исходить из интерфейса сайта.', 403)
            return
        port = self.server.server_port
        hosts = {f'localhost:{port}', f'127.0.0.1:{port}'}
        if port == 80:
            hosts.update({'localhost', '127.0.0.1'})
        if self.headers.get('Host') not in hosts:
            raise InputError('Подключитесь по локальному адресу сервера.', 403)
        origin = self.headers.get('Origin')
        if origin and origin not in {f'http://{host}' for host in hosts}:
            raise InputError('Запрос должен исходить из локального интерфейса.', 403)

    def json_body(self):
        if self.headers.get_content_type() != 'application/json':
            raise InputError('Ожидаются данные в формате JSON.', 415)
        try:
            size = int(self.headers.get('Content-Length', '0'))
        except ValueError as exc:
            raise InputError('Некорректный размер запроса.') from exc
        if not 1 <= size <= 8192:
            raise InputError('Размер запроса выходит за допустимые пределы.', 413)
        try:
            data = json.loads(self.rfile.read(size))
        except (ValueError, RecursionError) as exc:
            raise InputError('Не удалось прочитать JSON.') from exc
        if not isinstance(data, dict):
            raise InputError('Ожидается объект JSON.')
        return data

    def do_GET(self):
        self.handle_request(self.read_route)

    def do_POST(self):
        self.handle_request(self.write_route)

    def do_PUT(self):
        self.handle_request(self.update_route)

    def handle_request(self, route):
        try:
            self.check_host()
            route(urlsplit(self.path))
        except InputError as exc:
            self.json_response(exc.status, {'error': str(exc)})
        except pymysql.MySQLError as exc:
            self.log_error('MySQL: %s', exc)
            self.json_response(503, {'error': 'Хранилище временно недоступно. Повторите попытку.'})
        except (ConnectionError, TimeoutError):
            self.close_connection = True

    def read_route(self, url):
        if url.path in ASSETS:
            filename, mime = ASSETS[url.path]
            self.respond(200, (WEB / filename).read_bytes(), mime)
            return

        params = parse_qs(url.query, keep_blank_values=True)

        def get(name, default=''):
            return params.get(name, [default])[0]

        warehouse = self.server.warehouse
        if url.path == '/api/status':
            self.json_response(200, warehouse.status())
        elif url.path == '/api/inventory':
            self.json_response(200, warehouse.inventory(get('q'), get('status', 'all')))
        elif url.path == '/api/movements':
            self.json_response(200, warehouse.movements(get('start'), get('end'), get('kind', 'all'), get('q')))
        elif url.path in ('/api/report', '/api/report.csv'):
            report = warehouse.report(get('start'), get('end'))
            if url.path.endswith('.csv'):
                self.respond(200, report_csv(report), 'text/csv; charset=utf-8', f"warehouse-{report['start']}-{report['end']}.csv")
            else:
                self.json_response(200, report)
        else:
            raise InputError('Страница не найдена.', 404)

    def write_route(self, url):
        warehouse = self.server.warehouse
        if url.path == '/api/products':
            self.json_response(201, warehouse.add_product(self.json_body()))
        elif url.path == '/api/movements':
            result = warehouse.add_movement(self.json_body())
            self.json_response(200 if result['replayed'] else 201, result)
        else:
            raise InputError('Страница не найдена.', 404)


    def update_route(self, url):
        # PUT /api/products/<id> — изменить карточку товара
        match = re.fullmatch(r'/api/products/([1-9][0-9]{0,9})', url.path)
        if not match:
            raise InputError('Страница не найдена.', 404)
        self.json_response(200, self.server.warehouse.update_product(int(match.group(1)), self.json_body()))


class WarehouseServer(ThreadingHTTPServer):
    def __init__(self, port, warehouse, public=False):
        self.warehouse = warehouse
        self.public = public
        super().__init__(('0.0.0.0' if public else '127.0.0.1', port), WarehouseHandler)


def main():
    parser = argparse.ArgumentParser(description='Локальная система складского учёта')
    public = bool(os.environ.get('PORT'))
    parser.add_argument('--port', type=int, default=int(os.environ.get('PORT', 8077)))
    parser.add_argument('--demo', action='store_true', help='заполнить пустую базу демонстрационными данными')
    mysql = parser.add_argument_group('подключение к MySQL (по умолчанию — как в XAMPP: root без пароля)')
    mysql.add_argument('--db', help='имя базы данных (по умолчанию warehouse или MYSQL_DATABASE)')
    mysql.add_argument('--host', help='адрес сервера MySQL (127.0.0.1 или MYSQL_HOST)')
    mysql.add_argument('--mysql-port', type=int, help='порт MySQL (3306 или MYSQL_PORT)')
    mysql.add_argument('--user', help='пользователь MySQL (root или MYSQL_USER)')
    mysql.add_argument('--password', help='пароль MySQL (пустой или MYSQL_PASSWORD)')
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error('допустимый номер порта от 0 до 65535')
    try:
        warehouse = Warehouse({'database': args.db, 'host': args.host, 'port': args.mysql_port,
                               'user': args.user, 'password': args.password})
    except ValueError as exc:
        parser.error(str(exc))
    config = warehouse.config
    try:
        with WarehouseServer(args.port, warehouse, public) as server:
            warehouse.initialize(args.demo)
            print(f'Складской учёт: http://127.0.0.1:{server.server_port}/', flush=True)
            print(f"База данных MySQL: {config['user']}@{config['host']}:{config['port']}/{config['database']}", flush=True)
            print('Просмотр таблиц: http://localhost/phpmyadmin\nДля остановки нажмите Ctrl+C.', flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except pymysql.MySQLError as exc:
        code = exc.args[0] if exc.args else None
        hint = {
            2003: 'MySQL не отвечает. Запустите MySQL в панели XAMPP (кнопка Start) и повторите.',
            1045: 'Неверный логин или пароль MySQL. Укажите --user и --password.',
            1698: 'MySQL отказал в доступе этому пользователю. Укажите --user и --password.',
            1044: 'У пользователя нет прав на эту базу данных.',
        }.get(code, '')
        parser.exit(1, f'Ошибка MySQL: {exc}\n{hint}\n')
    except OSError as exc:
        parser.exit(1, f'Ошибка запуска: {exc}\n')


if __name__ == '__main__':
    main()
