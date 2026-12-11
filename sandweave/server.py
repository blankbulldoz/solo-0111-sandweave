import argparse
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore

from .archive_db import Database
from .assets import file_asset
from .faults import Fault
from .limits import MAX_CONNECTIONS
from .operations import run_operation
from .reply import respond
from .request import body


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(4)

    def check_origin(self):
        port = self.server.server_port
        local = {f'127.0.0.1:{port}', f'localhost:{port}'}
        if port == 80:
            local.update(('127.0.0.1', 'localhost'))
        host = self.headers.get('Host', '').lower()
        origin = self.headers.get('Origin')
        if host not in local or (origin is not None and origin.lower() != f'http://{host}'):
            raise Fault('origin', '请通过本机工位地址访问。', status=403)

    def do_GET(self):
        try:
            self.check_origin()
            data, mime = file_asset(self.path.partition('?')[0])
            respond(self, 200, data, mime)
        except Fault as error:
            respond(self, error.status, error.payload())

    def do_POST(self):
        try:
            self.check_origin()
            if not self.path.startswith('/api/') or '/' in self.path[5:]:
                raise Fault('not_found', '没有此入口。', status=404)
            result = run_operation(self.path[5:], body(self), self.server.database)
            respond(self, 200, result)
        except Fault as error:
            respond(self, error.status, error.payload())
        except sqlite3.Error:
            respond(self, 503, {'error': {'code': 'archive_busy', 'message': '交接暂时不可用，请稍后再试。'}})
        except (TimeoutError, ConnectionError):
            self.close_connection = True

    def log_message(self, format, *args):
        return


class Station(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, database):
        self.database = database
        self.slots = BoundedSemaphore(MAX_CONNECTIONS)
        super().__init__(address, Handler)

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            try:
                request.settimeout(0.25)
                request.sendall(b'HTTP/1.0 503 Service Unavailable\r\nContent-Length: 0\r\n\r\n')
            except OSError:
                pass
            finally:
                self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()


def main():
    parser = argparse.ArgumentParser(description='砂纹交接台')
    parser.add_argument('--port', type=int, default=8111)
    parser.add_argument('--archive', default='.sandweave/impressions.sqlite')
    args = parser.parse_args()
    with Station(('127.0.0.1', args.port), Database(args.archive)) as server:
        print(f'交接台：http://127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
