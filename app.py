import argparse
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs, urlsplit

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
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'")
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

    def handle_request(self, route):
        try:
            self.check_host()
            route(urlsplit(self.path))
        except InputError as exc:
            self.json_response(exc.status, {'error': str(exc)})
        except sqlite3.Error as exc:
            self.log_error('SQLite: %s', exc)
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
        if url.path == '/api/inventory':
            self.json_response(200, warehouse.inventory(get('q'), get('status', 'all')))
        elif url.path == '/api/movements':
            self.json_response(200, warehouse.movements(get('start'), get('end'), get('kind', 'all')))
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


class WarehouseServer(ThreadingHTTPServer):
    def __init__(self, port, warehouse, public=False):
        self.warehouse = warehouse
        self.public = public
        super().__init__(('0.0.0.0' if public else '127.0.0.1', port), WarehouseHandler)


def main():
    parser = argparse.ArgumentParser(description='Локальная система складского учёта')
    public = bool(os.environ.get('PORT'))
    parser.add_argument('--port', type=int, default=int(os.environ.get('PORT', 8077)))
    parser.add_argument('--db', type=Path, help='путь к файлу SQLite')
    parser.add_argument('--demo', action='store_true', help='показать образец учёта на демонстрационных данных')
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error('допустимый номер порта от 0 до 65535')
    path = args.db or ROOT / 'data' / ('demo.sqlite3' if args.demo else 'warehouse.sqlite3')
    warehouse = Warehouse(path)
    try:
        with WarehouseServer(args.port, warehouse, public) as server:
            warehouse.initialize(args.demo)
            print(f'Складской учёт: http://127.0.0.1:{server.server_port}/', flush=True)
            print(f'База данных: {path.resolve()}\nДля остановки нажмите Ctrl+C.', flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, sqlite3.Error) as exc:
        parser.exit(1, f'Ошибка запуска: {exc}\n')


if __name__ == '__main__':
    main()
