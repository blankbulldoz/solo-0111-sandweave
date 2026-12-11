import json
from .limits import MEDIA


def respond(handler, status, content, mime=None):
    if mime is None and isinstance(content, bytes):
        mime = MEDIA
    elif mime is None:
        mime = 'application/json; charset=utf-8'
        content = json.dumps(content, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    handler.send_response(status)
    handler.send_header('Content-Type', mime)
    handler.send_header('Content-Length', str(len(content)))
    handler.send_header('Cache-Control', 'no-store')
    handler.send_header('X-Content-Type-Options', 'nosniff')
    handler.send_header('Connection', 'close')
    handler.end_headers()
    handler.close_connection = True
    handler.wfile.write(content)
